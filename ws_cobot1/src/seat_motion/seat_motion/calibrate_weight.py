"""Read-only robot client. Run on the motion server host with the cell stopped."""
import json
import os
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile

import rclpy
from std_srvs.srv import Trigger

from .grip_weight import POSES, calibration


def collect(read, prompt=input):
    data = {}
    for pose in POSES:
        data[pose] = {}
        for key, label in [('empty_n', '빈 그리퍼'), ('ref120_n', '실측 120 g 기준 시료')]:
            prompt(f'{pose} · {label} 준비 후 정지 상태에서 Enter (중단 Ctrl+C) ')
            values = []
            for _ in range(3):
                name, unit, value, suffix = read().split()
                if (name, unit, suffix) != (pose, 'Fz', 'N'):
                    raise ValueError(f'요청 자세 {pose}, 측정 자세 {name}')
                values.append(float(value))
            if max(values) - min(values) > .5:
                raise ValueError(f'{pose} 반복 측정 불안정 {values}')
            data[pose][key] = median(values)
            print(f'{pose} {label} {median(values):.6f} N')
        delta = data[pose]['ref120_n'] - data[pose]['empty_n']
        if not .8 <= abs(delta) <= 1.55:
            raise ValueError(f'{pose} 기준 시료와 빈 상태 차이 확인 필요 {delta:.3f} N')
    return data


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile('w', dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
    try:
        tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
        for pose in POSES:
            calibration(tmp, pose)
        if path.exists():
            with NamedTemporaryFile('wb', dir=path.parent, prefix='grip_weight.',
                                    suffix='.bak', delete=False) as backup:
                backup.write(path.read_bytes())
                print('이전 보정 백업', backup.name)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    rclpy.init()
    node = rclpy.create_node('calibrate_weight')
    client = node.create_client(Trigger, '/motion_server/sample_lift_fz')

    def read():
        future = client.call_async(Trigger.Request())
        rclpy.spin_until_future_complete(node, future, timeout_sec=8.)
        if not future.done():
            raise TimeoutError('측정 응답 없음')
        response = future.result()
        if not response.success:
            raise RuntimeError(response.message)
        return response.message

    try:
        if not client.wait_for_service(timeout_sec=4.):
            raise RuntimeError('실물 모션 서버의 sample_lift_fz 서비스 확인 필요')
        from rclpy.parameter_client import AsyncParameterClient
        params = AsyncParameterClient(node, '/motion_server')
        if not params.wait_for_services(timeout_sec=4.):
            raise RuntimeError('모션 서버 파라미터 서비스 연결 실패')
        future = params.get_parameters(['weight_calibration'])
        rclpy.spin_until_future_complete(node, future, timeout_sec=4.)
        if not future.done() or not future.result().values[0].string_value:
            raise RuntimeError('보정 파일 경로 조회 실패')
        path = Path(future.result().values[0].string_value).expanduser()
        if not path.is_absolute():
            raise ValueError('보정 경로에 절대 경로 필요')
        print('자동 운전 중지 필요. 이동·개폐 명령 없이 측정합니다. 저장 위치', path)
        save(path, collect(read))
        print('보정 저장 완료', path)
    except (KeyboardInterrupt, EOFError, Exception) as exc:
        raise SystemExit(f'보정 중단 · {exc}') from None
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
