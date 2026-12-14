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

from common import (POSE_HELP, CsvLogger, load_config, load_poses, read_csv,  # noqa: E402
                    save_pose)
from robot import SafetyError  # noqa: E402
from trials import COMMANDS, ESTIMATE_MIN  # noqa: E402

HELP = {
    'jog': '노트북에서 로봇 조금씩 움직이기 + 닿기 직전 찾기(touch) + 좌표 저장(save)',
    'where': '현재 위치(TCP)와 힘 값 보기 (연결·센서 확인용)',
    'grip': '그리퍼 닫기',
    'release': '그리퍼 열기',
    'teach': '현재 TCP 위치를 이름 붙여 poses.yaml 에 저장 (직접 교시 후 엔터)',
    'poses': '교시 좌표 목록과 빠진 것 보기',
    'report': '데이터 폴더의 CSV 로 report.md 와 그래프 만들기',
    't11_chain': '1-1 측정 사슬: 도마 ⓐⓑⓒ 0→28N 각 5회',
    't12_tare': '1-2 27점 공중 힘 → 영점 주기',
    't13_speed': '1-3 접근 속도별 접촉 높이',
    't14_force': '1-4 목표 힘별 깊이',
    't15_recovery': '1-5 누름 간격별 회복',
    't16_repeat': '1-6 같은 점 10회 반복성',
    't17_scan': '1-7 27점 스캔 (--rep, --angle, --sheet)',
    't19_tool': '1-9 도구 (지금은 그리퍼 끝만)',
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
            continue
        if name in ('poses', 'where', 'grip', 'release'):
            continue
        if name == 'jog':
            s.add_argument('--dry-run', action='store_true', help='가짜 로봇으로 연습')
            continue
        if name == 'report':
            s.add_argument('folder', help='예: data/2026-12-15')
            continue
        s.add_argument('--dry-run', action='store_true', help='로봇 대신 가짜 로봇으로 경로·데이터 미리 보기')
        s.add_argument('-y', '--yes', action='store_true', help='시작 확인 엔터 생략')
        s.add_argument('--tool', choices=['finger', 'indenter'], help='config 의 tool 덮어쓰기')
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


def cmd_teach(name, cfg):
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
    finally:
        robot.close()


def cmd_simple(cmd, cfg):
    """where / grip / release: 로봇에 짧게 붙었다 떨어지는 명령."""
    from robot import DsrRobot
    robot = DsrRobot(cfg, load_poses(), node_name=f'day1_{cmd}')
    try:
        if cmd == 'grip':
            robot.grip()
            print('  그리퍼 닫음 (DO1=0, DO2=1)')
        elif cmd == 'release':
            robot.release()
            print('  그리퍼 엶 (DO2=0, DO1=1)')
        p = robot.posx()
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
  x+ x- y+ y- z+ z-   현재 단위만큼 이동 (베이스 기준, mm)
  숫자 (예: 1, 0.5)    이동 단위 바꾸기 (최대 20mm)
  touch               천천히 내려가 2N 닿으면 멈추고 0.5mm 올라감 (닿기 직전 위치)
  save 이름           현재 위치를 poses.yaml 에 저장 (예: save sponge_origin)
  grip / release      그리퍼 닫기 / 열기
  where               현재 위치·힘
  q                   끝
'''


def cmd_jog(args, cfg):
    """노트북에서 조그. 직접 교시·TP 를 못 쓸 때 교시용."""
    from robot import DsrRobot, FakeRobot
    poses = load_poses(demo=args.dry_run)
    robot = FakeRobot(cfg, poses) if args.dry_run else DsrRobot(cfg, poses, node_name='day1_jog')
    step, max_step, vel = 5.0, 20.0, 30.0
    touch_travel, touch_vel = 100.0, 5.0
    axes = {'x': 0, 'y': 1, 'z': 2}
    print(JOG_HELP)
    try:
        while True:
            p = robot.posx()
            try:
                line = input(f'[jog 단위 {step:g}mm | x={p[0]:.1f} y={p[1]:.1f} z={p[2]:.1f}] > ').strip()
            except EOFError:
                break
            if not line:
                continue
            cmd, *rest = line.split()
            try:
                if cmd == 'q':
                    break
                if cmd in ('h', 'help', '?'):
                    print(JOG_HELP)
                elif len(cmd) == 2 and cmd[0] in axes and cmd[1] in '+-':
                    t = list(p)
                    t[axes[cmd[0]]] += step if cmd[1] == '+' else -step
                    robot.move(t, vel=vel)
                elif cmd == 'touch':
                    robot.do_tare()
                    t = list(p)
                    t[2] -= touch_travel
                    hit, hp, _ = robot.move_until(t, cfg['press']['contact_n'], touch_vel)
                    if hit:
                        up = robot.posx()
                        up[2] = hp[2] + 0.5
                        robot.move(up, vel=10)
                        print(f'  닿음 z={hp[2]:.2f} → 0.5mm 위 z={up[2]:.2f} 에서 멈춤')
                    else:
                        print(f'  {touch_travel:g}mm 내려가도 닿지 않음')
                elif cmd == 'save' and rest:
                    if args.dry_run:
                        print(f'  (dry-run: 저장 안 함) {rest[0]} = {[round(v, 2) for v in p]}')
                    else:
                        save_pose(rest[0], p)
                        print(f'  저장: {rest[0]} = {[round(v, 2) for v in p]}')
                elif cmd == 'grip':
                    robot.grip()
                elif cmd == 'release':
                    robot.release()
                elif cmd == 'where':
                    f = robot.force()
                    print(f'  위치 {[round(v, 2) for v in p]}  힘(영점 후) {[round(v, 2) for v in f]}')
                else:
                    step = min(float(cmd), max_step)
                    if step <= 0:
                        raise ValueError
                    print(f'  이동 단위 {step:g}mm')
            except ValueError:
                print('  모르는 명령입니다. h 로 도움말')
            except SafetyError as e:
                print(f'  ⛔ {e}')
    except KeyboardInterrupt:
        print('\n  중단: 정지')
        robot.stop()
    finally:
        robot.close()


def run_test(args, cfg):
    from robot import DsrRobot, FakeRobot
    if args.tool:
        cfg['tool'] = args.tool
    if cfg['tool'] == 'indenter':
        raise SystemExit('압자(indenter)는 아직 지원하지 않습니다 (TODO). --tool finger 로 하세요.')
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
    if args.cmd in ('where', 'grip', 'release'):
        return cmd_simple(args.cmd, cfg)
    if args.cmd == 'teach':
        return cmd_teach(args.name, cfg)
    if args.cmd == 'report':
        from report import main as report_main
        return report_main([args.folder])
    return run_test(args, cfg)


if __name__ == '__main__':
    main()
