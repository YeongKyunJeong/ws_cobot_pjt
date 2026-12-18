"""Supervised calibration only. Never start alongside the automated cell."""
import argparse
import socket
from pathlib import Path
from threading import Thread
from types import SimpleNamespace
from time import sleep

import rclpy
from dsr_msgs2.srv import GetRobotState
from rclpy.executors import MultiThreadedExecutor
from std_srvs.srv import Trigger

from .calibrate_weight import collect, save
from .grip_weight import GripWeight, WeightFault
from .motion_server_VR19 import MotionServer, LIFT_STEP, RG2
from .unload.path import pass_plan
from .unload.server import UnloadServer, validate

CALIBRATION_SCALE = 0.80


def prefix(steps, is_lift):
    indices = [i for i, step in enumerate(steps) if is_lift(step)]
    if len(indices) != 1:
        raise RuntimeError('인양 경유점 확인 필요')
    return steps[:indices[0]+1]


def guard(n):
    n.check_cancel()
    names = n.get_node_names()
    if ('motion_server' in names or 'task_manager' in names
            or names.count('weight_teach') != 1):
        raise RuntimeError('통합 운전 또는 중복 서버 종료 필요')
    n.check_mode()
    n.verify_task_tcp('GripperDA_v1')
    if n.call_driver(n.state, GetRobotState.Request()).robot_state != 1:
        raise RuntimeError('로봇 대기 상태 필요')
    n.weight.wait_fresh()


def approach(n, pose, key, label):
    print(f'\n{pose} · {label} · 홈에서 시작, RG2 96 mm 개방 상태 필요')
    print('대상 쿠션을 제거하세요.' if key == 'empty_n' else
          '120 g 시료를 검사판 정렬 위치에 놓으세요.' if pose == 'unload' else
          '120 g 시료를 해당 픽업 위치에 놓으세요.')
    if pose == 'unload':
        print('분류는 검사판 밀기부터 실행합니다.')
    while True:
        answer = input(f'경로 확인 후 이동은 MOVE {pose}, 현재 인양점에서 측정만 하면 MEASURE, 종료 Q: ').strip()
        if answer.upper() == 'Q':
            raise RuntimeError('사용자 종료')
        if answer == 'MEASURE':
            guard(n)
            try:
                current = n.weight.lift_pose()
            except WeightFault as exc:
                print(exc)
                continue
            if current == pose:
                print('이동 없이 현재 자세에서 측정합니다.')
                return
            print('인양 자세 불일치. 이동하지 않았습니다.')
        elif answer == f'MOVE {pose}':
            break
        else:
            print(f'입력 불일치 · 이동하지 않았습니다. 이동하려면 MOVE {pose} 전체를 입력하세요.')
    if not n.busy.acquire(False):
        raise RuntimeError('서버 사용 중')
    try:
        guard(n)
        n.verify_home()
        with socket.create_connection((n.rg_ip, 502), timeout=5) as sock:
            grip = RG2(sock, n.unit)
            flags, width = grip.status()
            if flags & 3 or abs(width - 96) > 2:
                raise RuntimeError('빈 RG2 96 mm 개방 필요')
            grip.before_write = lambda: guard(n)
            if pose == 'unload':
                steps = prefix(pass_plan(), lambda s: s.reference == 'lift')
                moves = validate(n)
            else:
                offset = n.offsets[('load_1', 'load_2').index(pose)]
                path, = n.checked_path('GripperDA_v1', offsets=(offset,))
                steps = prefix(path, lambda s: s[0] == LIFT_STEP)
            guard(n)
            n.verify_home()
            if pose == 'unload':
                for step in steps:
                    guard(n)
                    if step.command == 'width':
                        if step.target == 15:
                            grip.set_width(15, grip_force_n=40)
                        elif step.target != 96:
                            raise RuntimeError('분류 개폐 순서 확인 필요')
                    else:
                        UnloadServer.perform(SimpleNamespace(node=n), step, moves, CALIBRATION_SCALE)
            else:
                n.execute_cycle(grip, steps, 'GripperDA_v1', scale=CALIBRATION_SCALE,
                                progress=lambda _: guard(n),
                                after_lift=n.check_cancel)
    finally:
        n.busy.release()
    if n.weight.lift_pose() != pose:
        raise RuntimeError('인양 자세 불일치')
    print('인양 자세 확인 완료 · 자동 측정 중')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume-empty', action='store_true',
                        help='현재 load_1 인양 자세에서 첫 빈 측정만 이동 없이 진행')
    parser.add_argument('--continue-saved', action='store_true')
    args = parser.parse_args()
    rclpy.init(args=['--ros-args', '-r', '__node:=weight_teach',
                     '-p', 'real:=true', '-p', 'rg2_ip:=192.168.1.1'])
    n = MotionServer()
    n.weight = GripWeight(n)
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(n)
    thread = Thread(target=executor.spin, daemon=True)
    thread.start()

    def read():
        guard(n)
        reply = n.weight.sample_service(None, Trigger.Response())
        if not reply.success:
            raise RuntimeError(reply.message)
        return reply.message

    try:
        print(f"보정 이동 속도·가속도 배율 {CALIBRATION_SCALE:.0%}")
        print('실물 보정 전용 · 매회 측정 후 작업자가 안전하게 시료 회수 및 홈 복귀 필요')
        sleep(1.)
        n.cycle_active = True
        guard(n)
        def prepare(pose, key, label):
            if args.resume_empty and (pose, key) == ('load_1', 'empty_n'):
                if n.weight.lift_pose() != pose:
                    raise RuntimeError('현재 자세가 load_1 인양점과 다릅니다')
                input('이동 없음 · 빈 그리퍼가 닫혀 있고 정지했으면 측정 Enter: ')
                return
            approach(n, pose, key, label)

        path = Path(n.weight.path).expanduser()
        partial = path.with_suffix('.partial.json')
        data = collect(read, approach=prepare, partial=partial, resume=args.continue_saved)
        save(path, data)
        partial.unlink(missing_ok=True)
        print('저장 완료. 마지막 인양 자세 유지 중. 현장 절차에 따라 복구하세요.')
    except (KeyboardInterrupt, EOFError, Exception) as exc:
        raise SystemExit(f'보정 중단 {exc} · 자동 복귀 없음. 실제 정지 여부 확인 필요') from None
    finally:
        n.cycle_active = False
        executor.shutdown()
        thread.join(1.)
        n.destroy_node()
        rclpy.try_shutdown()
