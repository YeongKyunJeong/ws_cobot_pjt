# seat_ui: ui_bridge (PyQt HMI)

시트 쿠션 검사 셀의 화면입니다. 계약서대로 PyQt 앱 하나 안에 rclpy 노드 `ui_bridge`가 같이 돕니다.
버튼은 `/cell/*` 서비스를 부르고, 토픽은 화면과 SQLite 이력으로 갑니다. 웹 서버는 없습니다.

## 빌드 · 실행

```bash
sudo apt install python3-pyqt5 python3-numpy python3-scipy python3-matplotlib python3-flask fonts-noto-cjk
cd ~/ws_cobot_pjt/ws_cobot1
colcon build --packages-select seat_interfaces seat_ui
source install/setup.bash

ros2 run seat_ui ui_bridge                 # 실제 셀
ros2 launch seat_ui ui_bridge.launch.py    # 토픽 이름을 인자로 바꿀 때
ros2 run seat_ui ui_bridge_demo            # 로봇 · ROS 없이 데모 (python3 -m seat_ui 도 같음)
```

로그인은 `admin` / `0000`입니다. 데모에서만 `Ctrl+E` = 테스트 오류, `Ctrl+D` = 통신 끊김 / 복구.

### 작업자용 웹 화면 (읽기 전용)

HMI를 켜면 웹 서버(Flask)가 같이 떠서, 같은 네트워크의 다른 PC가 브라우저로 볼 수 있습니다.
다른 PC에는 ROS나 설치가 필요 없습니다.

- 주소: `http://<HMI PC IP>:8080` (지금 셀 PC는 `http://172.24.0.137:8080`)
- HMI에서 로그인 전이면 "HMI 로그인이 필요합니다", 로그인하면 메인 화면(지금은 "안녕하세요")이 나옵니다.
  화면이 2초마다 `/api/state`를 읽어 새로고침 없이 바뀌고, HMI가 꺼지면 "HMI에 연결할 수 없어요"를 보여 줍니다.
- 포트: 실제 셀은 `ros2 run seat_ui ui_bridge --ros-args -p web_port:=8080`
  (launch는 `web_port:=8080`), 데모는 `SEAT_WEB_PORT=8080 python3 -m seat_ui`. 0이면 끕니다.
  포트가 쓰이고 있거나 Flask가 없으면 웹 화면만 빠지고 HMI는 그대로 뜹니다.
- 웹 화면에는 로그인이 없고, 로봇을 움직이는 명령도 없습니다 (보기만).

## 쓰는 ROS 인터페이스

| 방향 | 이름 | 타입 | 화면 |
|---|---|---|---|
| 구독 | `/cell/state` | CellState (best effort) | 상태등, 단계, 수량. 5초 안 오면 "연결 끊김" |
| 구독 | `/cell/alarm` | Alarm | 알람 이력, 로그 |
| 구독 | `/inspection/point` | MeasurePoint | 누름 시트, 실시간 히트맵, 점 측정 표 |
| 구독 | `/inspection/live` | MeasurePoint (best-effort) | 점 상세 "측정 중인 점": 누르는 동안의 힘 · 누른 깊이 (ok = false, 결과 아님) |
| 구독 | `/inspection/judged` | InspectionResult | 측정 직후 판정 미리 보기 (발행될 때만) |
| 구독 | `/inspection/result` | InspectionResult | 최종 판정, 단계 시간, DB 저장 |
| 구독 | `/dsr01/joint_states` | JointState | 로봇 상태 창: 각도(rad → 도), 토크(effort) |
| 구독 | `/onrobot_joint_states` | JointState | 그리퍼 폭 (`seat_motion/gripper.py`와 같은 환산) |
| 호출 | `/cell/start` · `pause` · `resume` · `reset` · `emergency_stop` | std_srvs/Trigger | 하단 버튼 |
| 호출 | `/dsr01/dsr_controller2/aux_control/get_joint_torque` | dsr_msgs2/GetJointTorque | joint_states의 effort가 비었거나 0 · NaN뿐일 때만 5 Hz |
| 호출 | `/dsr01/dsr_controller2/aux_control/get_current_velx` · `get_tool_force` | dsr_msgs2/GetCurrentVelx · GetToolForce (ref = base) | 아래 바 속도 · 외력, 각 5 Hz (`motion_poll_hz`, 0이면 끔) |

서비스 응답은 최대 6초 기다리고, 기다리는 동안에도 화면은 움직입니다 (리셋 응답 중에도 비상정지가 눌림).
비상정지 서비스가 응답하지 않으면 "컨트롤러의 비상정지 버튼을 누르세요"를 띄웁니다.

### 아직 팀 쪽에 없는 것 (있으면 쓰고, 없으면 이렇게 동작)

- `MeasurePoint.stiffness_pct`: 실제 inspect_server는 기준이 27점을 다 모아야 생겨서 PRESS27 점을 NaN으로 보냅니다.
  NaN이면 화면이 깊이로 강성 %를 어림합니다 (`convert.estimate_stiffness`): 같은 시트 · 같은 그룹(가장자리 13 / 안쪽 14)의
  깊이 중앙값 대비, 시트 10점 · 그룹 4점부터. 점이 들어올 때마다 지금까지 받은 모든 점을 다시 계산하므로, 10점째에 1~10번이
  한꺼번에 히트맵에 나옵니다. 표에서는 `*`, 점 상세에서는 "(어림)"으로 표시하고, 판정이 오면 `stiffness_map`으로 바뀝니다.
  데모도 PRESS27 강성을 NaN으로 보냅니다.
- `MeasurePoint.contact_z_mm`(두께): 검사 노드의 `board_z_mm`(seat_scan.yaml)가 비어 있으면 상대 두께(mm, + = 두꺼움)가 옵니다.
  실시간 점은 그 시트 첫 점 대비, 판정의 `thickness_map`은 같은 그룹 중앙값 대비(기울기 보정)입니다. 화면은 20mm 미만이면 상대값으로 보고
  `+0.5`처럼 부호를 붙입니다. 전부 NaN일 때만 "두께 값이 오지 않아요"라고 안내합니다.
- `/inspection/judged`: 아무도 안 내면 판정 색 · 판정 결과는 `/inspection/result`(배출 후)에 나옵니다.
- `dsr_msgs2`: 없으면 토크 서비스 없이 effort만 씁니다. 둘 다 없으면 "토크 값이 오지 않아요"를 보여 줍니다.
  두산 드라이버(`dsr_hardware2`)는 effort를 채우지 않아 NaN으로 오므로, 실제 로봇에서는 토크 서비스 값이 표시됩니다.
  일부 관절만 NaN이면 그 관절만 `-`로 표시합니다.

### 파라미터

| 이름 | 기본값 |
|---|---|
| `cell_ns` | `/cell` |
| `joint_states_topic` | `/dsr01/joint_states` |
| `gripper_topic` | `/onrobot_joint_states` |
| `joint_torque_service` | `/dsr01/dsr_controller2/aux_control/get_joint_torque` |
| `service_timeout_s` | `6.0` |
| `robot_rate_hz` | `10.0` (관절 · 그리퍼를 화면에 넘기는 최대 빈도) |
| `torque_poll_hz` | `5.0` |
| `velx_service` | `/dsr01/dsr_controller2/aux_control/get_current_velx` |
| `tool_force_service` | `/dsr01/dsr_controller2/aux_control/get_tool_force` |
| `motion_poll_hz` | `5.0` |

## 좌표와 27점

- 메시지 좌표(로봇 베이스 mm)를 그대로 화면 글자 · 로그 · DB에 씁니다.
- 그릴 때만 시트 좌표로 바꿉니다: 로봇 = 시트 + (305, -127.5). 1번 점 = 시트 (30, 30) = 로봇 (335, -97.5), 27번 = (545, 142.5).
- 점 번호는 팀 27점 표 순서입니다 (1번이 시트 좌표 왼쪽 아래). 누름 시트 그림은 반시계 방향으로 90도 돌려서 보여 줍니다 (`VIEW_ROTATE_CCW`). 실제로 보는 방향과 다르면 `constants.py`의 `VIEW_FLIP_X` / `VIEW_FLIP_Y` / `VIEW_ROTATE_CCW`를 바꾸세요.
- CHECK9 점(`kind` = CHECK9)은 의심점마다 30 × 24 mm 간격 3×3의 둘레 8점이고, `zone`이 출발 PRESS27 점 번호입니다. 누름 시트에 주황 +로 그리고, 누른 순서대로 이름표 `n-1` ~ `n-8`(n = zone)을 붙입니다. 같은 자리를 다시 누른 값(실패 재측정)은 새 이름 없이 값만 바꿉니다.
- **측정 중인 점 (실시간):** 누르는 동안 점 상세에 힘(25 N 막대) · 누른 깊이가 `/inspection/live`로 바뀌고, 그 점의 `/inspection/point`가 오면 "방금 잰 점"에 최종값이 나옵니다. 지금 누르는 점을 고르면 그 칸도 실시간입니다. 1.5초 동안 안 오면(일시정지 등) 실시간 칸을 지웁니다.
- **점 상세 그래프 2개 (오른쪽 위 · 아래, 같은 점):** 검사 노드가 `/inspection/live`를 점마다 최대 25 Hz로 보냅니다. 지금 누르는 점이 있으면 그 점, 없으면 고른 점 · 마지막 점을 굵게, 같은 그룹(가장자리 · 안쪽)의 다른 점을 회색으로 겹칩니다.
  - 위 **힘-깊이 곡선:** 오른쪽 위에 이 점의 K7-22 / 같은 그룹 중앙값(N/mm).
  - 아래 **실시간 강성:** 순간 강성 ΔF/Δd(0.8 mm 구간)를 접촉(3 N)한 뒤의 시간(s)에 따라 그립니다. 빨간 점선 = 같은 그룹 K7-22 중앙값.
  - **판정 구간 (7~22 N = K7-22 구간):** 그래프 왼쪽 위 배지와 띠 색으로 보입니다. 구간 전 = 옅은 파랑, 지나는 중 = 주황(곡선의 구간 부분도 주황으로 굵게), 22 N을 넘으면 초록 "판정 구간 통과 ✓ K7-22 값"과 7 N · 22 N 지점 · 할선을 그립니다. 22 N에 못 닿고 끝나면 회색 "못 채움". 강성 그래프는 그 구간을 지난 시간을 세로 띠로 칠하고 K7-22 값을 가로 선으로 그립니다.
- 화면 그래프는 25 Hz 근사라 검사 노드가 판정에 쓴 값과 조금 다를 수 있습니다. 판정 값은 `/inspection/point` · `/inspection/judged`가 기준입니다.
- 점 고르기: 누름 시트에서 27점과 CHECK9 점(+ 9 mm 안)을 누르면 오른쪽 "점 상세"에 값이 나오고, 점 측정 표에서도 같은 줄이 선택됩니다 (표는 27점 다음에 CHECK9 점을 누른 순서대로).
- 히트맵도 누름 시트와 같은 방향(회전 · 뒤집기)으로 그립니다. 그래서 히트맵에서 고른 점의 파란 동그라미가 그림의 점과 겹칩니다.

## 화면 동작 요약

- **창 크기:** 기본 1920 × 1080(FHD 16:9)으로 화면 가운데에 뜹니다(`app.py`의 `WINDOW_SIZE`). 글꼴 · 여백은 이 크기에 맞췄습니다. 최대화를 풀면 다시 이 크기로 돌아옵니다.
- **단계 칩:** 작동 중이면 지금 단계 칩에 밝은 띠가 지나가고, 다음 단계 쪽 화살표(›››)가 흐릅니다. 일시정지 · 오류면 화살표가 멈춘 채 주황 · 빨강으로 보입니다.
- **점 측정 · 소요시간 버튼:** 오른쪽 점 상세 · 알람 이력 패널 맨 아래 왼쪽에 있습니다. 로봇 상태 버튼은 로그 줄 오른쪽에 그대로 있습니다.
- **측정 중:** 지금 누르는 점은 파랑(작동 중이면 1.2초마다 색이 진해졌다 옅어지고 둘레로 물결이 퍼짐, 일시정지면 멈춤), 다 잰 점은 **측정 완료**(진한 청회색, 판정 전)로 채워집니다. 히트맵은 받은 점만으로 그립니다. NaN은 건너뜁니다.
- **판정:** 측정 완료 점이 정상(초록)으로 바뀌고, 문제 구역의 점은 재작업 · 불합격 색으로 바뀝니다. `/inspection/judged`가 없으면 배출 후 `/inspection/result`에서 바뀝니다.
  - 기공(이상 영역): 지름은 재지 않으므로(`defect_d_mm` · `defect_depth_mm` = NaN) 기호 위치(이상 영역의 가장 이상한 점)가 속한 CHECK9 구역의 출발 PRESS27 점을 칠합니다. 기호가 PRESS27 점 위면 그 점, CHECK9 점을 모르면(이력) 가장 가까운 점.
  - 두꺼움 · 얇음: 중앙값 ±3 mm 밖의 점.
  - 판정 결과 칸은 등급 · 불량 유형 · 위치 · 표시 · 두께 · 비고입니다 (지름 · 위/아래 칸 없음).
  누름 시트에 펜으로 그릴 기호(보라)를 겹쳐 그립니다. 히트맵에는 색과 값만 있습니다.
- **측정 실패(ok = false):** 연보라 점, 로그 WARN.
- **히트맵 보간:** 27점 값을 scipy thin-plate RBF로 보간합니다. 측정점에서는 값이 정확히 같고, 측정값의 최솟값 ~ 최댓값 밖으로는 나가지 않게 자릅니다 (점이 3개 미만 · 한 줄뿐이거나 scipy가 없으면 거리 가중 평균). 2D와 3D가 같은 보간을 씁니다.
- **히트맵 2D / 3D:** 히트맵 보기에서 왼쪽 `2D` · `3D` 버튼으로 고릅니다. 3D는 matplotlib 곡면입니다 (`heat3d.py`): 축은 로봇 베이스 mm와 실제 값(강성 % · 두께 mm), 오른쪽에 색 막대, 높이는 값 그대로입니다 (강성: + 단단함 위, - 무름 아래 / 두께: 두꺼울수록 위). 처음 각도는 2D와 같은 방향에서 비스듬히 본 모양이고, 축 안을 끌어서 돌리고, 두 번 누르면 처음 각도입니다 (3D에서는 점을 고르지 않음. 누름 시트 · 2D에서 고른 점은 파란 동그라미로 보임). matplotlib가 없으면 QPainter로 그린 간단한 3D가 대신 나옵니다.
- 필요한 패키지: `python3-scipy`, `python3-matplotlib` (package.xml에 적음, Ubuntu 24.04 apt).
- **재개:** 일시정지에서만. task_manager가 멈춘 Action을 같은 시트로 다시 보냅니다 (투입 · 측정 · 표시 · 배출은 1 · 4 · 7 · 10단계부터). 측정(4~6단계)은 홈을 거쳐 1번 점부터 다시 재므로, 화면은 재개할 때(또는 1번 점이 다시 오면) 그 시트의 이전 측정값을 버립니다 (DB 점은 `discarded` = 1). 데모도 4단계 처음부터 다시 합니다.
- **리셋:** 일시정지 · 오류 · 비상정지에서만. 알람을 지우고 지금 시트의 측정값 · 단계 시간을 버립니다. 홈에 닿을 때까지 상태는 그대로라 그동안 재개 · 리셋 버튼을 막습니다. READY가 되면 task_manager는 그 시트를 같은 번호로 1단계부터 다시 검사합니다.
- **단계 시간:** 작동(RUNNING) 중인 시간만 단계별로 더합니다 (task_manager의 `step_times`와 같은 방식).
- **속도:** HMI는 속도를 다루지 않습니다 (보여 주지도, `/cell/set_speed`를 부르지도, 저장하지도 않음). task_manager의 값이 그대로 쓰입니다.
- **로봇 상태 창:** 토크 막대는 URDF 관절 토크 한계(J1 · J2 163, J3 96, J4~J6 50 N·m) 대비입니다.
- **속도 · 외력 (아래 바, 도움말 왼쪽, 글자만):** 속도 = 로봇 손끝(TCP) 이동 속도 √(vx²+vy²+vz²), 10 mm/s 미만은 소수 한 자리, 1000 mm/s부터 m/s. 외력 = 툴(그리퍼)이 받는 힘의 크기 √(Fx²+Fy²+Fz²) N과 괄호 안 Fz(base 기준, 스폰지가 위로 밀어 올리면 +: 누르는 동안 +). 두산은 힘 센서 없이 관절 토크로 어림하므로 쉬고 있어도 몇 N이 나올 수 있습니다. 2초 동안 안 오면 '-'. 두산 서비스를 5 Hz로 부르므로 드라이버가 바쁠 때 늦게 바뀔 수 있습니다.
- **점 상세 "재작업 · 불합격 대상인 이유":** 판정 뒤 주황 · 빨강 점(누름 시트 색과 같은 기준, `flagged_points`)을 고르면 표 아래에 짧은 이유가 나옵니다 (`judge_help.point_reasons`). 기공: 강성 %, 3×3 결과(이상 영역 · 작은 기공), 기호 자리(이름표 · 좌표)와 기호, 등급이 된 이유(1곳 2열 · 2줄 이내 / 2곳 이상 / 3열 · 3줄 이상 / 다른 점이 얇음). 두께: 중앙값 대비 ± mm와 기준. 기호가 그려진 3×3 확인 점을 골라도 나옵니다. 판정 메시지에 이유 글이 없어서 이 값들로 다시 풀어 씁니다.
- **점 상세 글자 크기:** 스크롤 바가 생기지 않게 패널 높이에 맞춰 글자를 자동으로 줄입니다 (100 % ~ 64 %, 7단계). 줄이는 건 바로, 키우는 건 1초 넘게 들어갈 때만이라 점 사이에 실시간 칸이 잠깐 빠져도 글자가 오락가락하지 않습니다. 창 크기가 바뀌면 다시 맞춥니다.
- **판정 방법 창 (로그 줄 오른쪽, 로봇 상태 옆):** 처음 보는 사람용 설명 (`judge_help.py`). 위에는 지금 보는 시트가 왜 그 등급인지(의심점과 3×3 결과, 두께, 등급, 기호), 아래에는 순서(27점 → 의심점 → 3×3 확인 → 등급 → 기호), 지표 4개와 두께, 손실 %, CHECK9 점수, 등급표가 있습니다. 검사 노드의 bands.py · check9.py · grading.py를 따르므로 그쪽 수치가 바뀌면 함께 고칩니다.
- **히트맵 부담:** 3D는 matplotlib으로 한 번 그리는 데 약 0.1초가 걸려, 값이나 고른 점이 바뀌었을 때만 다시 그리고, 잇달아 바뀌면 0.3초 모아서 한 번만, 화면에 안 보이면 볼 때 그립니다 (곡면 격자 30×30). 2D 그림은 지금 보는 것 한 장만 들고 있고, 최종 그림은 `~/.seat_hmi/heatmaps`에 파일로만 저장합니다.
- **재연결 (EX-12):** 셀이 도는 중에 HMI를 켜면 지금 상태를 받아 새 작업 기록으로 이어서 보여 줍니다.
- **창 닫기:** 대기 · 일시정지 · 비상정지에서 닫을 수 있습니다 (리셋으로 홈에 가는 중이면 막음). 작동 중 · 오류에서는 막고, 연결이 끊겼으면 닫을 수 있습니다.

## 이력 (SQLite)

`~/.seat_hmi/history.db` (환경 변수 `SEAT_HMI_DIR`로 위치 변경), 히트맵 PNG는 `~/.seat_hmi/heatmaps/`.

| 표 | 내용 |
|---|---|
| `runs` | 작업 시작 1회 = 한 줄 |
| `sheets` | 등급, 결함, 27점 지도, `step_times`(11개, 건너뜀 -1), `cycle_time_s`, `note` |
| `points` | 점 측정 (`stiffness_pct`, `zone`, `ok`, 리셋 · 측정 재시작으로 버린 값은 `discarded` = 1) |
| `alarms` · `logs` | 알람, 로그 |
| `heatmaps` | 최종 히트맵 PNG 경로 |

## 파일

| 파일 | 내용 |
|---|---|
| `ui_bridge.py` | 노드 진입점 (rclpy 초기화 → 창) |
| `ros_backend.py` | rclpy 노드. 구독 · 서비스 호출, 뒤쪽 스레드에서 spin |
| `convert.py` | 메시지 → dict, 강성 어림. rclpy · Qt 없이 시험 |
| `sim_backend.py` | 데모 백엔드 (같은 시그널 · 메서드) |
| `app.py` | 창, 데모 진입점 |
| `main_page.py` · `login_page.py` · `widgets.py` · `drawing.py` · `style.py` | 화면 |
| `history_db.py` | SQLite 이력 |
| `web/server.py` · `web/state.py` · `web/static/index.html` | 작업자용 웹 화면 (Flask, 읽기 전용) |
| `constants.py` | 상수, 27점 표, 좌표 변환, 목표 시간, 관절 · 그리퍼 환산 |

## 시험

```bash
colcon test --packages-select seat_ui && colcon test-result --verbose
```

`test_convert.py`는 27점 표(팀 표와 대조), 좌표 변환, 그리퍼 환산, 메시지 변환, 강성 어림을 봅니다.
