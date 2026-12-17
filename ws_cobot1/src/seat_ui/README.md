# seat_ui: ui_bridge (PyQt HMI)

시트 쿠션 검사 셀의 화면입니다. 계약서대로 PyQt 앱 하나 안에 rclpy 노드 `ui_bridge`가 같이 돕니다.
버튼은 `/cell/*` 서비스를 부르고, 토픽은 화면과 SQLite 이력으로 갑니다. 웹 서버는 없습니다.

## 빌드 · 실행

```bash
sudo apt install python3-pyqt5 python3-numpy fonts-noto-cjk
cd ~/ws_cobot_pjt/ws_cobot1
colcon build --packages-select seat_interfaces seat_ui
source install/setup.bash

ros2 run seat_ui ui_bridge                 # 실제 셀
ros2 launch seat_ui ui_bridge.launch.py    # 토픽 이름을 인자로 바꿀 때
ros2 run seat_ui ui_bridge_demo            # 로봇 · ROS 없이 데모 (python3 -m seat_ui 도 같음)
```

로그인은 `admin` / `0000`입니다. 데모에서만 `Ctrl+E` = 테스트 오류, `Ctrl+D` = 통신 끊김 / 복구.

## 쓰는 ROS 인터페이스

| 방향 | 이름 | 타입 | 화면 |
|---|---|---|---|
| 구독 | `/cell/state` | CellState (best effort) | 상태등, 단계, 수량, 속도. 5초 안 오면 "연결 끊김" |
| 구독 | `/cell/alarm` | Alarm | 알람 이력, 로그 |
| 구독 | `/inspection/point` | MeasurePoint | 누름 시트, 실시간 히트맵, 점 측정 표 |
| 구독 | `/inspection/judged` | InspectionResult | 측정 직후 판정 미리 보기 (발행될 때만) |
| 구독 | `/inspection/result` | InspectionResult | 최종 판정, 단계 시간, DB 저장 |
| 구독 | `/dsr01/joint_states` | JointState | 로봇 상태 창: 각도(rad → 도), 토크(effort) |
| 구독 | `/onrobot_joint_states` | JointState | 그리퍼 폭 (`seat_motion/gripper.py`와 같은 환산) |
| 호출 | `/cell/start` · `pause` · `resume` · `reset` · `emergency_stop` | std_srvs/Trigger | 하단 버튼 |
| (호출 안 함) | `/cell/set_speed` | SetSpeed | 화면에서 속도 설정은 일단 뺐습니다 (백엔드 `set_speed()`는 남아 있음) |
| 호출 | `/dsr01/dsr_controller2/aux_control/get_joint_torque` | dsr_msgs2/GetJointTorque | joint_states의 effort가 비었거나 0 · NaN뿐일 때만 5 Hz |

서비스 응답은 최대 6초 기다리고, 기다리는 동안에도 화면은 움직입니다 (리셋 응답 중에도 비상정지가 눌림).
비상정지 서비스가 응답하지 않으면 "컨트롤러의 비상정지 버튼을 누르세요"를 띄웁니다.

### 아직 팀 쪽에 없는 것 (있으면 쓰고, 없으면 이렇게 동작)

- `MeasurePoint.stiffness_pct`: 없으면 화면이 깊이로 강성 %를 어림합니다. 같은 시트 · 같은 그룹(가장자리 13 / 안쪽 14)의
  깊이 중앙값 대비, 시트 10점 · 그룹 4점부터. 표에서는 `*`, 점 상세에서는 "(어림)"으로 표시하고, 판정이 오면 `stiffness_map`으로 바뀝니다.
- `/inspection/judged`: 아무도 안 내면 판정 색 · 판정 결과는 `/inspection/result`(배출 후)에 나옵니다.
- `seat_interfaces/SetSpeed`: 타입이 없으면 속도를 보내지 않고 로그에 경고만 남기고 시작합니다.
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

## 좌표와 27점

- 메시지 좌표(로봇 베이스 mm)를 그대로 화면 글자 · 로그 · DB에 씁니다.
- 그릴 때만 시트 좌표로 바꿉니다: 로봇 = 시트 + (305, -127.5). 1번 점 = 시트 (30, 30) = 로봇 (335, -97.5), 27번 = (545, 142.5).
- 점 번호는 팀 27점 표 순서입니다 (1번이 왼쪽 아래). 실제로 보는 방향과 다르면 `constants.py`의 `VIEW_FLIP_X` / `VIEW_FLIP_Y`를 바꾸세요.

## 화면 동작 요약

- **측정 중:** 점이 초록으로 채워지고 히트맵은 받은 점만으로 그립니다. NaN은 건너뜁니다.
- **판정:** 결함 원 안의 점이 재작업 · 불합격 색으로 바뀝니다. 두꺼움 · 얇음은 중앙값 ±3 mm 밖의 점입니다.
  누름 시트에 기공 범위(초록 원)와 펜으로 그릴 기호(보라)를 겹쳐 그립니다. 히트맵에는 색과 값만 있습니다.
- **측정 실패(ok = false):** 연보라 점, 로그 WARN.
- **재개:** 일시정지에서만. task_manager가 멈춘 Action을 같은 시트로 다시 보냅니다 (투입 · 표시 · 배출은 1 · 7 · 10단계부터, 측정을 이어서 할지는 inspection_node가 정함). 데모는 측정이면 멈춘 점부터 이어 갑니다.
- **리셋:** 일시정지 · 오류 · 비상정지에서만. 알람을 지우고 지금 시트의 측정값 · 단계 시간을 버립니다. 홈에 닿을 때까지 상태는 그대로라 그동안 재개 · 리셋 버튼을 막습니다. READY가 되면 task_manager는 그 시트를 같은 번호로 1단계부터 다시 검사합니다.
- **단계 시간:** 작동(RUNNING) 중인 시간만 단계별로 더합니다 (task_manager의 `step_times`와 같은 방식).
- **속도:** 하단 바는 `/cell/state`의 `speed_pct`(지금 적용 중인 속도)를 읽기 전용으로 보여 줍니다. 화면에서 바꾸지 않으므로 task_manager의 값(처음 50 %)이 그대로 쓰입니다.
- **로봇 상태 창:** 토크 막대는 URDF 관절 토크 한계(J1 · J2 163, J3 96, J4~J6 50 N·m) 대비입니다.
- **재연결 (EX-12):** 셀이 도는 중에 HMI를 켜면 지금 상태를 받아 새 작업 기록으로 이어서 보여 줍니다.
- **창 닫기:** 작동 중에는 막습니다. 연결이 끊겼으면 닫을 수 있습니다.

## 이력 (SQLite)

`~/.seat_hmi/history.db` (환경 변수 `SEAT_HMI_DIR`로 위치 변경), 히트맵 PNG는 `~/.seat_hmi/heatmaps/`.

| 표 | 내용 |
|---|---|
| `runs` | 작업 시작 1회 = 한 줄 |
| `sheets` | 등급, 결함, 27점 지도, `step_times`(11개, 건너뜀 -1), `cycle_time_s`, `speeds`, `note` |
| `points` | 점 측정 (`stiffness_pct`, `zone`, `ok`, 리셋으로 버린 값은 `discarded` = 1) |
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
| `constants.py` | 상수, 27점 표, 좌표 변환, 목표 시간, 관절 · 그리퍼 환산 |

## 시험

```bash
colcon test --packages-select seat_ui && colcon test-result --verbose
```

`test_convert.py`는 27점 표(팀 표와 대조), 좌표 변환, 그리퍼 환산, 메시지 변환, 강성 어림을 봅니다.
