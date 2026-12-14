#!/usr/bin/env python3
"""1일차 시험 진입점.

  python3 day1.py <명령> [옵션]
  python3 day1.py --help          명령 목록
  python3 day1.py t16_repeat --dry-run     로봇 없이 경로·데이터 미리 보기
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (POSE_HELP, CsvLogger, load_config, load_poses, read_csv, sponge_report,  # noqa: E402
                    save_pose)
from robot import SafetyError  # noqa: E402
from trials import COMMANDS, ESTIMATE_MIN  # noqa: E402

HELP = {
    'jog': '키로 로봇 움직이기(방향키·u·d) + 닿기 직전 찾기(t) + 좌표 저장(s)',
    'where': '현재 위치(TCP)·로봇 상태·모드·힘 값 보기 (연결·센서 확인용)',
    'reset': '안전 정지(SAFE_STOP)·서보 꺼짐(SAFE_OFF) 해제 + 자동 모드',
    'grip': '그리퍼 닫기',
    'release': '그리퍼 열기',
    'teach': '현재 TCP 위치를 이름 붙여 poses.yaml 에 저장 (직접 교시 후 엔터)',
    'poses': '교시 좌표 목록과 빠진 것 보기',
    'report': '데이터 폴더의 CSV 로 report.md 와 그래프 만들기',
    't0_check': '0 좌표 확인: 스펀지 꼭짓점 4곳·E1·E2·가운데 10mm 위로 차례로 가서 멈춤 (누르지 않음)',
    't11_chain': '1-1 측정 사슬: 윗면 두 점, 스펀지 있음·없음 각 5회 (중간에 스펀지 치움)',
    't12_tare': '1-2 27점 공중 힘 → 영점 주기',
    't13_speed': '1-3 접근 속도별 접촉 높이',
    't14_force': '1-4 목표 힘별 깊이',
    't15_recovery': '1-5 누름 간격별 회복',
    't16_repeat': '1-6 같은 점 10회 반복성',
    't17_scan': '1-7 27점 스캔 (--rep, --angle, --sheet)',
    't19_finger': '1-9 손가락 끝 점검: 틈, 폼 끼임 10회, 열고 닫은 뒤 기준점 5N·30N 10회',
    't110_signal': '1-10 기공 신호 (시편 ③, --part abc)',
    't2_cycle': '시험 2 한 사이클 (--cycles, --auto)',
}


class Ctx:
    def __init__(self, robot, cfg, poses, log, args):
        self.robot, self.cfg, self.poses, self.log, self.args = robot, cfg, poses, log, args

    def ask(self, what, summary=True):
        if summary:
            mode = '가짜 로봇(dry-run): 로봇은 움직이지 않음' if self.args.dry_run else \
                f'실제/virtual 로봇, 속도 {self.cfg["robot"]["speed_scale"] * 100:.0f}%'
            est = ESTIMATE_MIN.get(self.args.cmd)
            print('\n' + '=' * 70)
            print(f'[{self.args.cmd}] {what}')
            print(f'  {mode} | 도구 {self.cfg["tool"]} | 누름 방식 {self.cfg["press"]["method"]} '
                  f'| 힘 상한 {self.cfg["press"]["force_max"]}N | z 하한 {self.robot.z_floor}')
            if est:
                print(f'  예상 소요 약 {est}분 | 기록: {self.log.path}')
            print('  중단: Ctrl+C (힘 제어 해제 후 위로 빠짐)')
            print('=' * 70)
        if self.args.yes:
            return
        input('  → 엔터로 시작 / Ctrl+C 로 취소 ')


def build_parser():
    p = argparse.ArgumentParser(description='1일차 타당성 시험', formatter_class=argparse.RawTextHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True, metavar='<명령>',
                           help='\n'.join(f'{k:14s} {v}' for k, v in HELP.items()))
    for name in HELP:
        s = sub.add_parser(name, help=HELP[name])
        if name == 'teach':
            s.add_argument('name', help='좌표 이름 (python3 day1.py poses 로 목록 보기)')
            s.add_argument('values', nargs='*', type=float,
                           help='TP 에서 읽은 X Y Z A B C (주면 로봇 연결 없이 저장)')
            continue
        if name in ('poses', 'where', 'grip', 'release', 'reset'):
            continue
        if name == 'jog':
            s.add_argument('--dry-run', action='store_true', help='가짜 로봇으로 연습')
            continue
        if name == 'report':
            s.add_argument('folder', help='예: data/2026-12-15')
            continue
        s.add_argument('--dry-run', action='store_true', help='로봇 대신 가짜 로봇으로 경로·데이터 미리 보기')
        s.add_argument('-y', '--yes', action='store_true', help='시작 확인 엔터 생략')
        s.add_argument('--n', type=int, help='반복 횟수 덮어쓰기')
        if name == 't17_scan':
            s.add_argument('--rep', type=int, default=1, help='스캔 반복 횟수')
            s.add_argument('--angle', type=float, default=90.0, help='회마다 돌려 놓는 각도 (기록용)')
            s.add_argument('--sheet', default='1', help='시트 이름 (①이면 1, ②면 2)')
        if name == 't110_signal':
            s.add_argument('--part', default='abc', help='a, b, c 중 할 부분 (예: --part ab)')
        if name == 't2_cycle':
            s.add_argument('--cycles', type=int, default=3)
            s.add_argument('--auto', action='store_true', help='단계마다 멈추지 않고 연속')
    return p


def cmd_poses():
    poses = load_poses()
    for k in sorted(set(POSE_HELP) | set(poses)):
        v = poses.get(k)
        mark = '  ' if v else '❌'
        print(f'{mark} {k:18s} {v if v else "(교시 필요)"}\n      {POSE_HELP.get(k, "")}')
    print('\n[스펀지 배치]')
    print('\n'.join(sponge_report(load_config(), poses)))


def cmd_teach(name, cfg, values=None):
    if values:
        return _teach_values(name, values)
    from robot import DsrRobot
    if name not in POSE_HELP:
        print(f'⚠️ 처음 보는 이름입니다: {name} (그래도 저장합니다)')
    print(f'[teach] {name}: {POSE_HELP.get(name, "")}')
    robot = DsrRobot(cfg, load_poses(), node_name='day1_teach')
    try:
        input('  로봇을 직접 교시로 위치에 놓은 뒤 엔터 ')
        pose = robot.posx()
        save_pose(name, pose)
        print(f'  저장: {name} = {[round(v, 2) for v in pose]}')
        if name.startswith('sponge_'):
            print('\n'.join(sponge_report(cfg, load_poses())))
    finally:
        robot.close()


def cmd_simple(cmd, cfg):
    """where / grip / release: 로봇에 짧게 붙었다 떨어지는 명령."""
    from robot import DsrRobot
    robot = DsrRobot(cfg, load_poses(), node_name=f'day1_{cmd}')
    try:
        if cmd == 'reset':
            _reset(robot)
        elif cmd == 'grip':
            robot.grip()
            print('  그리퍼 닫음 (DO1=0, DO2=1)')
        elif cmd == 'release':
            robot.release()
            print('  그리퍼 엶 (DO2=0, DO1=1)')
        p = robot.posx()
        if hasattr(robot, 'dr'):
            from robot import MODE_NAMES, STATE_NAMES
            st = robot.dr.get_robot_state()
            md = robot.dr.get_robot_mode()
            print(f'  로봇 상태: {STATE_NAMES.get(st, st)}  |  모드: {MODE_NAMES.get(md, md)}')
            if st not in (1, 2):
                a = robot.dr.get_last_alarm()
                print(f'  ⚠️ 움직일 수 없는 상태. 마지막 알람 group={a.group} index={a.index}')
        fs = []
        for _ in range(10):
            fs.append(robot.raw_force())
            robot.sleep(0.1)
        mean = [sum(f[i] for f in fs) / len(fs) for i in range(6)]
        spread = [max(f[i] for f in fs) - min(f[i] for f in fs) for i in range(3)]
        import time
        last, changes, t0 = None, 0, time.monotonic()
        while time.monotonic() - t0 < 1.0:
            f = tuple(robot.raw_force()[:3])
            if f != last:
                changes, last = changes + 1, f
        print(f'  힘 값 갱신: 1초에 {changes}번 (≈{changes}Hz)')
        print(f'  위치 [x, y, z, a, b, c] = {[round(v, 2) for v in p]}')
        print(f'  힘 평균 [fx, fy, fz] = {[round(v, 2) for v in mean[:3]]} N  '
              f'(1초 동안 10회 흔들림 {[round(v, 2) for v in spread]} N)')
    finally:
        robot.close()


JOG_HELP = '''
  방향키 ↑↓  x 앞뒤      ←→  y 좌우      u / d  위 / 아래   (베이스 기준)
  1~6        이동 단위 (config jog.steps, 기본 0.5 / 1 / 2 / 5 / 10 / 50mm)
             x·y 는 빠르게(jog.vel_xy), z 는 천천히(jog.vel_z)
  t          touch: 천천히 내려가 2N 닿으면 멈추고 0.5mm 위로 (닿기 직전 위치)
  s          현재 위치 저장 (이름 입력, 예: sponge_origin)
  g / r      그리퍼 닫기 / 열기
  w          현재 위치·힘          h  도움말          q  끝
  Ctrl+C     중단
  ※ 키를 꾹 눌러도 한 번에 한 칸만 움직이고, 움직이는 동안 눌린 키는 버린다.
'''

KEY_MOVES = {'\x1b[A': (0, +1), '\x1b[B': (0, -1),     # ↑ ↓  → x
             '\x1b[D': (1, +1), '\x1b[C': (1, -1),     # ← →  → y
             'u': (2, +1), 'd': (2, -1)}


# 한글 입력 상태(두벌식)에서 눌린 키 → 영문 키. Caps Lock(대문자)도 소문자로.
HANGUL_KEYS = dict(zip('ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔㅁㄴㅇㄹㅎㅗㅓㅏㅣㅋㅌㅊㅍㅠㅜㅡ',
                       'qwertyuiopasdfghjklzxcvbnm'))


class _Keys:
    """터미널을 한 글자 입력 모드(cbreak)로. Ctrl+C 는 그대로 동작."""

    def __init__(self):
        import termios
        import tty
        self.termios, self.tty = termios, tty
        self.fd = sys.stdin.fileno()
        self.old = termios.tcgetattr(self.fd)

    def __enter__(self):
        self.tty.setcbreak(self.fd)
        return self

    def __exit__(self, *exc):
        self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.old)

    def read(self):
        import os
        import select
        b = os.read(self.fd, 1)
        if b == b'\x1b':  # 방향키: ESC [ A
            while select.select([self.fd], [], [], 0.05)[0] and len(b) < 3:
                b += os.read(self.fd, 1)
            return b.decode(errors='ignore')
        if b[0] >= 0xC0:  # UTF-8 여러 바이트 글자 (한글 등)
            need = 2 if b[0] >= 0xE0 else 1
            need += 1 if b[0] >= 0xF0 else 0
            while need and select.select([self.fd], [], [], 0.05)[0]:
                b += os.read(self.fd, 1)
                need -= 1
        ch = b.decode(errors='ignore')
        return HANGUL_KEYS.get(ch, ch.lower() if ch.isascii() else ch)

    def flush(self):
        """움직이는 동안 쌓인 키 입력 버림 (꾹 누름으로 계속 움직이는 것 방지)."""
        self.termios.tcflush(self.fd, self.termios.TCIFLUSH)

    def line(self, prompt):
        self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.old)
        try:
            return input(prompt).strip()
        finally:
            self.tty.setcbreak(self.fd)


def cmd_jog(args, cfg):
    """노트북에서 키로 조그. 직접 교시·TP 를 못 쓸 때 교시용."""
    from robot import DsrRobot, FakeRobot
    if not sys.stdin.isatty():
        raise SystemExit('jog 는 터미널에서 직접 실행하세요 (키 입력 필요)')
    jc = cfg['jog']
    poses = load_poses(demo=args.dry_run)
    robot = FakeRobot(cfg, poses, verbose=False) if args.dry_run else \
        DsrRobot(cfg, poses, node_name='day1_jog')
    steps = [float(v) for v in jc['steps']]
    step = steps[min(2, len(steps) - 1)]
    sign = {0: jc.get('up_x', 1), 1: jc.get('left_y', 1), 2: 1}
    print(JOG_HELP)

    def status(msg=''):
        p = robot.posx()
        print(f'\r[단위 {step:g}mm] x={p[0]:8.2f} y={p[1]:8.2f} z={p[2]:8.2f}  {msg}'.ljust(78),
              end='', flush=True)

    try:
        with _Keys() as keys:
            status()
            while True:
                k = keys.read()
                msg = ''
                try:
                    if k == 'q':
                        break
                    if k in KEY_MOVES:
                        axis, d = KEY_MOVES[k]
                        t = robot.posx()
                        t[axis] += d * sign[axis] * step
                        robot.move(t, vel=jc['vel_z'] if axis == 2 else jc['vel_xy'])
                    elif k.isdigit() and 1 <= int(k) <= len(steps):
                        step = steps[int(k) - 1]
                    elif k == 't':
                        status('touch: 내려가는 중...')
                        robot.do_tare()
                        p = robot.posx()
                        t = list(p)
                        t[2] -= jc['touch_travel']
                        hit, hp, _ = robot.move_until(t, cfg['press']['contact_n'], jc['touch_vel'])
                        if hit:
                            up = robot.posx()
                            up[2] = hp[2] + 0.5
                            robot.move(up, vel=10)
                            msg = f'닿음 z={hp[2]:.2f} → 0.5mm 위'
                        else:
                            msg = f'{jc["touch_travel"]:g}mm 내려가도 안 닿음'
                    elif k == 's':
                        print()
                        name = keys.line('  저장할 이름 (취소: 엔터): ')
                        if name:
                            p = robot.posx()
                            if args.dry_run:
                                msg = f'(dry-run 저장 안 함) {name}'
                            else:
                                save_pose(name, p)
                                msg = f'저장: {name}'
                    elif k == 'g':
                        robot.grip()
                        msg = '그리퍼 닫음'
                    elif k == 'r':
                        robot.release()
                        msg = '그리퍼 엶'
                    elif k == 'w':
                        f = robot.force()
                        p = robot.posx()
                        print(f'\n  위치 {[round(v, 2) for v in p]}  힘(영점 후) {[round(v, 2) for v in f]}')
                    elif k == 'h':
                        print(JOG_HELP)
                    elif k and not k.isascii():
                        msg = f'"{k}" ← 한글 입력 상태예요. 한/영 키로 영문으로 바꾸세요'
                    elif k.strip():
                        msg = f'"{k}" 는 없는 키 (h: 도움말)'
                except SafetyError as e:
                    msg = f'⛔ {e}'
                keys.flush()
                status(msg)
    except KeyboardInterrupt:
        print('\n  중단: 정지')
        robot.stop()
    finally:
        print()
        robot.close()


def _reset(robot):
    """SAFE_STOP → 2(CONTROL_RESET_SAFE_STOP), SAFE_OFF → 3(CONTROL_SERVO_ON). 원인은 TP 에서 먼저 확인."""
    import rclpy
    from dsr_msgs2.srv import SetRobotControl
    from robot import STATE_NAMES
    st = robot.dr.get_robot_state()
    a = robot.dr.get_last_alarm()
    print(f'  현재 상태: {STATE_NAMES.get(st, st)}  |  마지막 알람 group={a.group} index={a.index}')
    control = {5: 2, 9: 2, 3: 3, 10: 3}.get(st)
    if control is None:
        print('  해제할 상태가 아닙니다.' if st in (1, 2) else '  이 상태는 reset 으로 풀 수 없습니다. TP 를 확인하세요.')
        return
    what = '안전 정지 해제' if control == 2 else '서보 ON'
    input(f'  로봇 주변에 사람·물건이 없는지 확인했으면 엔터 → {what} (취소: Ctrl+C) ')
    cli = robot.node.create_client(SetRobotControl, 'dsr_controller2/system/set_robot_control')
    cli.wait_for_service(timeout_sec=5.0)
    req = SetRobotControl.Request()
    req.robot_control = control
    fut = cli.call_async(req)
    rclpy.spin_until_future_complete(robot.node, fut, timeout_sec=5.0)
    robot.sleep(1.0)
    st = robot.dr.get_robot_state()
    print(f'  {what} 요청 → 현재 상태: {STATE_NAMES.get(st, st)}')
    if st in (1, 2):
        robot.ensure_autonomous()
        print('  ✅ 움직일 수 있는 상태입니다.')
    else:
        print('  ⚠️ 아직 해제되지 않았습니다. TP 의 알람 내용을 확인하세요.')


def _teach_values(name, v):
    """TP 화면에서 읽은 값으로 저장 (sodreal 없이). 숫자 6개, 베이스 기준, TCP=GripperDA_v1."""
    if len(v) != 6:
        raise SystemExit(f'숫자 6개(X Y Z A B C)가 필요합니다. 받은 개수: {len(v)}')
    if name not in POSE_HELP:
        print(f'⚠️ 처음 보는 이름입니다: {name} (그래도 저장합니다)')
    b = v[4]
    if abs(abs(b) - 180) > 10:
        print(f'⚠️ B={b:g}° 입니다. 그리퍼가 수직 아래면 B 가 180 근처여야 합니다. 자세를 확인하세요.')
    old = load_poses().get(name)
    save_pose(name, v)
    print(f'  저장: {name} = {v}' + (f'  (이전 {old})' if old else ''))
    if name.startswith('sponge_'):
        print('\n'.join(sponge_report(load_config(), load_poses())))


def run_test(args, cfg):
    from robot import DsrRobot, FakeRobot
    poses = load_poses(demo=args.dry_run)
    pc = cfg['press']
    meta = dict(method=pc['method'], contact_n=pc['contact_n'], approach_vel=pc['approach_vel'],
                press_vel=pc['press_vel'], target_n=pc['target_n'],
                tare_each=pc['tare_each_point'], speed_scale=cfg['robot']['speed_scale'])
    robot = FakeRobot(cfg, poses) if args.dry_run else DsrRobot(cfg, poses)
    log = CsvLogger(args.cmd, cfg['tool'], dry_run=args.dry_run, meta=meta)
    ctx = Ctx(robot, cfg, poses, log, args)
    ok = False
    try:
        COMMANDS[args.cmd](ctx)
        ok = True
    except KeyboardInterrupt:
        print('\n⛔ 중단 (Ctrl+C): 정지 → 힘·순응 해제 → 위로 빠짐')
        robot.safe_retreat()
    except SafetyError as e:
        print(f'\n⛔ 안전 중단: {e}')
        robot.safe_retreat()
    finally:
        path = log.close()
        print(f'\n기록: {path}  ({len(log.rows)}행, 기록 주기 {log.sample_hz()}Hz)')
        robot.close()
    if ok and log.rows:
        from report import quick_summary
        _, rows = read_csv(path)
        lines, decide = quick_summary(args.cmd, rows, cfg, path.parent / 'report')
        print('\n--- 결과 요약 ---')
        for line in lines:
            print(line)
        for a, b, _, d in decide:
            print(f'  ▶ {a}: {b} [{d}]')


def main(argv=None):
    args = build_parser().parse_args(argv)
    cfg = load_config()
    if args.cmd == 'poses':
        return cmd_poses()
    if args.cmd == 'jog':
        return cmd_jog(args, cfg)
    if args.cmd in ('where', 'grip', 'release', 'reset'):
        return cmd_simple(args.cmd, cfg)
    if args.cmd == 'teach':
        return cmd_teach(args.name, cfg, args.values)
    if args.cmd == 'report':
        from report import main as report_main
        return report_main([args.folder])
    return run_test(args, cfg)


if __name__ == '__main__':
    main()
