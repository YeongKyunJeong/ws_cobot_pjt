# D-1 시트 쿠션 검사 셀

M0609 + RG2로 시트 쿠션을 여러 지점 눌러 두께·강성 지도를 만들고, 내부 결함의 위치·크기·깊이까지 재서 PASS / REWORK / FAIL / MANUAL로 판정하는 품질 게이트.
상세 내용은 [`docs/D-1 시트 쿠션 검사 셀 프로젝트 기획서.docx`](docs/) 참고.
역할 사이에 주고받는 것·타입·역할별 할 일은 [`docs/D-1 통합 계약서(팀원별).docx`](<docs/D-1 통합 계약서(팀원별).docx>) 참고. 타입은 `seat_interfaces` 파일이 기준.

## 폴더 구조

```
ws_cobot_pjt/
├── docs/                    프로젝트 문서 (기획서, 실행 방법, 설정 정리)
├── ws_cobot1/               ROS2 프로젝트 워크스페이스
│   └── src/
│       ├── seat_interfaces  사용자 정의 msg/srv/action           (PM)
│       ├── seat_task        task_manager: 11단계 상태 머신        (PM)
│       ├── seat_motion      motion_server: Action 4개, 정밀 누름  (ROS2 로봇 제어)
│       ├── seat_inspection  csct_main: 탄성 검사, inspection_node: 판정·다음 측정 지시
│       ├── seat_test        fake_evaluate, fake_publisher (검사 / 백·프)
│       └── seat_ui          ui_bridge: PyQt5 화면 + rclpy 노드, SQLite 이력 (백엔드·프론트엔드)
├── ws_dsr/                  두산 M0609 + RG2 실행 환경
│   └── src/                 (submodule: cobot_rg2)
└── archive/                 프로젝트와 무관한 실습 코드 보관 (빌드 제외, COLCON_IGNORE)
```

## 빌드

```bash
# 1) 두산 드라이버
cd ws_dsr && colcon build && source install/setup.bash
# 2) 프로젝트 패키지
cd ../ws_cobot1 && colcon build && source install/setup.bash
```

`build/`, `install/`, `log/`는 git에 올리지 않는다. 각자 클론 후 직접 빌드한다.

## 화면 실행

화면과 ROS 노드가 한 프로세스(`ui_bridge`)에서 돈다. 이력은 같은 프로세스가 SQLite에 저장한다.

```bash
ros2 run seat_ui ui_bridge        # 실제 셀 (로그인 admin / 0000)
ros2 run seat_ui ui_bridge_demo   # 로봇 · ROS 없이 데모
```

이력은 `~/.seat_hmi/history.db`, 히트맵 PNG는 `~/.seat_hmi/heatmaps/`에 쌓인다. 위치는 환경 변수 `SEAT_HMI_DIR`로 바꾼다.
토픽 · 서비스 이름과 화면 구성은 [`ws_cobot1/src/seat_ui/README.md`](ws_cobot1/src/seat_ui/README.md) 참고.

## 탄성 검사 좌표 미리보기

빌드한 워크스페이스에서 아래 명령을 실행하면 로봇을 움직이지 않고 BASE 기준 측정 좌표(mm)를 출력한다.

```bash
ros2 run seat_inspection csct_main --ros-args \
  --params-file "$(ros2 pkg prefix --share seat_inspection)/config/seat_scan.yaml" -p execute:=false
```
