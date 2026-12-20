# D-1 자동차 시트 쿠션 검사 셀

두산 M0609 협동로봇과 OnRobot RG2로 쿠션을 눌러 기공 의심 영역을 찾고, 펜으로 표시한 뒤 등급별로 분류합니다. 작업자는 PyQt HMI에서 검사 진행 상황과 결과를 확인하고, 같은 네트워크에서는 읽기 전용 웹 화면으로 작업을 관찰할 수 있습니다.

**공정**　투입 → 정렬 → 121점 압입 → 기공 판정 → 필요 시 마킹 → 분류 및 기록

| 목적 | 따라 할 순서 | 필요한 장비 |
|---|---|---|
| 화면과 검사 흐름 시연 | [1. 설치](#install) → [2. 클론](#clone) → [3. 데모](#demo) | Ubuntu 데스크톱 PC |
| 로봇을 연결한 통합 운전 | 1 → 2 → [4. 드라이버와 셀 빌드](#build) → [5. 실기 실행](#run) | M0609, RG2, 컴퓨트 박스, 교시된 검사 셀 |
| 설치 후 다시 실행 | [5. 실기 실행](#run) 또는 [3. 데모](#demo) | 기존 빌드 유지 |

> **실기 주의**　통합 launch의 기본값은 `mode:=real`입니다. 로봇 없이 검토할 때는 `ui_bridge_demo`를 사용하세요. 실기용 좌표와 보정값은 팀 설비 기준입니다. 장비를 연결하기 전에 [현장 점검 항목](#safety)을 확인하세요.

<a id="install"></a>
## 1. Ubuntu와 ROS 2 설치

기준 환경은 **Ubuntu 24.04 LTS (Noble, amd64) · ROS 2 Jazzy · 시스템 Python 3.12 · Bash**입니다. HMI에는 그래픽 세션이 필요하며 권장 해상도는 1920×1080입니다. 다른 ROS 배포판이나 Conda 환경이 자동으로 로드되지 않는 터미널을 사용하세요.

### 1.1 ROS 2 패키지 저장소 등록

Jazzy가 설치되어 있고 `/opt/ros/jazzy/setup.bash`가 있다면 1.2부터 진행하세요. 아래 명령은 [ROS 2 Jazzy 공식 Ubuntu 설치 안내](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)의 Noble 기준입니다.

```bash
sudo apt update
sudo apt install -y locales software-properties-common curl ca-certificates
sudo locale-gen en_US.UTF-8
export LANG=en_US.UTF-8
sudo add-apt-repository -y universe

ROS_APT_SOURCE_VERSION=$(curl -fsSL -o /dev/null -w '%{url_effective}' \
  https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
curl -fL "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.noble_all.deb" \
  -o /tmp/ros2-apt-source.deb
sudo dpkg -i /tmp/ros2-apt-source.deb
```

### 1.2 공통 도구와 화면 패키지 설치

```bash
sudo apt update
sudo apt install -y git build-essential cmake ros-jazzy-desktop ros-dev-tools \
  python3-venv python3-pyqt5 python3-numpy python3-matplotlib python3-flask \
  python3-yaml fonts-noto-cjk
source /opt/ros/jazzy/setup.bash
echo "$ROS_DISTRO"
python3 --version
colcon --help
```

`jazzy`, `Python 3.12.x`와 colcon 도움말이 나오면 준비 완료입니다. `ros-dev-tools` 의존성 충돌이 발생하면 `/etc/apt/sources.list.d/ubuntu.sources`의 Ubuntu 저장소에 `noble-updates`와 `noble-backports`가 포함됐는지 확인하세요.

<a id="clone"></a>
## 2. GitHub에서 클론

기본 경로는 `$HOME/ws_cobot1_pjt`입니다. 다른 위치를 쓰려면 첫 번째 줄만 바꾸세요. 아래에서 `D1_ROOT`는 `ws_cobot1`과 `ws_dsr`가 들어 있는 저장소 최상위 폴더입니다.

```bash
export D1_ROOT="$HOME/ws_cobot1_pjt"
git clone --recurse-submodules https://github.com/YeongKyunJeong/ws_cobot1_pjt.git "$D1_ROOT"
cd "$D1_ROOT"
git submodule status
```

이미 클론했다면 해당 저장소 안에서 아래 명령을 사용하세요. 기존 드라이버에 직접 수정한 내용이 있다면 먼저 보존하세요.

```bash
export D1_ROOT="$(git rev-parse --show-toplevel)"
cd "$D1_ROOT"
git submodule update --init --recursive
git submodule status
```

제출 버전 `eb0f44d`의 `ws_dsr/src`는 [cobot_rg2의 4d5657f](https://github.com/ahnisinc/cobot_rg2/tree/4d5657f36a160eedb533ab1c975cd8a30c3e53b2)를 참조합니다. 서브모듈 상태 맨 앞의 `-`는 미초기화, `+`는 다른 커밋을 뜻합니다. 프로젝트의 RT 패치를 적용하려면 고정된 버전을 사용하세요.

<a id="demo"></a>
## 3. 로봇 없이 HMI 데모 실행

1~2절에서 사용한 터미널에서 실행하세요. 새 터미널이라면 먼저 `export D1_ROOT="$HOME/ws_cobot1_pjt"`로 실제 클론 위치를 지정하세요. 데모 전용 빌드 경로를 사용해 이후 통합 빌드와 분리합니다.

```bash
source /opt/ros/jazzy/setup.bash
cd "$D1_ROOT/ws_cobot1"
colcon build --packages-up-to seat_ui --build-base build/demo --install-base install/demo
source install/demo/local_setup.bash
export SEAT_HMI_DIR="$HOME/.seat_hmi_demo"
ros2 run seat_ui ui_bridge_demo
```

1. HMI에서 **admin / 0000**으로 로그인합니다. 프로젝트에 포함된 시연용 고정 계정입니다.
2. **이번 작업 투입대**에서 검사할 칸을 고르고 **작업 시작**을 누릅니다.
3. 11×11 지도와 압입 곡선이 갱신되고 검사 뒤 등급이 표시되는지 확인합니다. 데모는 모의 데이터를 사용하며 실제 센서·드라이버 검증은 포함하지 않습니다.
4. 창을 닫아 종료합니다. 다음 실행부터는 위 명령 중 `colcon build`만 생략할 수 있습니다.

웹 화면은 HMI와 함께 시작합니다. 같은 PC에서 [localhost:8080](http://localhost:8080), 다른 PC에서 `http://<HMI PC의 IP>:8080`으로 접속합니다. 별도 인증 없이 모든 네트워크 인터페이스에서 열리므로 신뢰하는 네트워크에서만 사용하세요. 웹 없이 데모를 실행하려면 마지막 명령을 `SEAT_WEB_PORT=0 ros2 run seat_ui ui_bridge_demo`로 바꾸세요.

<a id="build"></a>
## 4. 실기용 드라이버와 프로젝트 빌드

### 4.1 추가 의존성

데모를 실행했다면 새 터미널을 열고 아래 첫 줄의 경로를 실제 클론 위치에 맞추세요. 이 절에서는 카메라 없는 M0609 + RG2 구성에 쓰는 드라이버 패키지만 빌드합니다. RealSense와 가상 제어기용 Docker는 이 경로에 필요하지 않습니다.

```bash
export D1_ROOT="$HOME/ws_cobot1_pjt"
cd "$D1_ROOT"
source /opt/ros/jazzy/setup.bash
sudo apt install -y libpoco-dev libyaml-cpp-dev python3-scipy python3-tk \
  python3-openpyxl python3-pytest ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-hardware-interface ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-xacro ros-jazzy-moveit-msgs ros-jazzy-backward-ros \
  ros-jazzy-kdl-parser ros-jazzy-ros-gz ros-jazzy-rosbag2 ros-jazzy-rosbag2-py

if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
fi
rosdep update
rosdep install --from-paths ws_cobot1/src ws_dsr/src/rg2/m0609_rg2_bringup \
  ws_dsr/src/doosan-robot2/{dsr_common2,dsr_msgs2,dsr_description2,dsr_hardware2,dsr_controller2,dsr_bringup2} \
  ws_dsr/src/onrobot-ros2/{onrobot_rg_msgs,onrobot_rg_description,onrobot_rg_control} \
  --ignore-src --rosdistro jazzy -y
```

RG2 통신에는 `pymodbus==3.6.9`를 사용합니다. 전용 가상환경에 설치하고 모듈 경로만 추가해 ROS와 colcon은 시스템 Python으로 실행합니다.

```bash
python3 -m venv "$HOME/.venvs/d1-rg2"
"$HOME/.venvs/d1-rg2/bin/python" -m pip install 'pymodbus==3.6.9'
export PYTHONPATH="$HOME/.venvs/d1-rg2/lib/python3.12/site-packages:${PYTHONPATH:-}"
python3 -c 'from pymodbus.client import ModbusTcpClient; import pymodbus; print(pymodbus.__version__)'
```

### 4.2 RT 패치 적용

검사와 인양 하중 확인은 약 100 Hz의 `/rt_topic/seat_probe`에서 시각·BASE Z·Fz를 받습니다. 고정된 드라이버 원본에는 이 토픽이 없어 **드라이버 빌드 전에** [RT 패치](ws_cobot1/tools/dsr_seat_probe.patch)를 적용해야 합니다.

```bash
cd "$D1_ROOT/ws_dsr/src"
PATCH="$D1_ROOT/ws_cobot1/tools/dsr_seat_probe.patch"
if git apply --reverse --check "$PATCH" 2>/dev/null; then
  echo "RT 패치가 이미 적용되어 있습니다."
elif git apply --check "$PATCH"; then
  git apply "$PATCH" && echo "RT 패치 적용 완료"
else
  echo "패치 불일치. 빌드를 중단하고 서브모듈 버전과 변경 내용을 확인하세요."
  git status --short
fi
```

이미 적용됐거나 적용 완료 메시지가 나올 때만 다음 단계로 진행하세요. 패치 후 상위 저장소에서 `ws_dsr/src`가 수정된 것으로 표시되는 것은 정상입니다.

### 4.3 드라이버 → 검사 셀 순서로 빌드

```bash
cd "$D1_ROOT/ws_dsr"
export MAKEFLAGS=-j4
colcon build --parallel-workers 3 --packages-select \
  dsr_common2 dsr_msgs2 dsr_description2 dsr_hardware2 dsr_controller2 dsr_bringup2 \
  onrobot_rg_msgs onrobot_rg_description onrobot_rg_control m0609_rg2_bringup \
  --cmake-args -DBUILD_TESTING=OFF
```

드라이버 **10개 패키지**가 모두 완료된 뒤 같은 터미널에서 실행하세요.

```bash
source "$D1_ROOT/ws_dsr/install/local_setup.bash"
cd "$D1_ROOT/ws_cobot1"
colcon build
source install/local_setup.bash
ros2 pkg list | grep '^seat_'
ros2 launch seat_task cell.launch.py --show-args
```

프로젝트 **6개 패키지**와 launch 인자 목록이 출력되어야 합니다. `--show-args`는 노드를 시작하지 않습니다. 빌드 결과인 `build/`, `install/`, `log/`는 클론한 PC에서 생성됩니다.

<a id="run"></a>
## 5. 실기 실행

<a id="safety"></a>
### 5.1 전원과 네트워크, 교시 상태 확인

| 항목 | 팀 설비 기준과 확인 사항 |
|---|---|
| 제어 PC | 장비와 통신 가능한 유선망 사용. 예를 들어 192.168.1.0/24에서 사용 중이지 않은 PC 주소 설정 |
| M0609 | 제어기 `192.168.1.100`, 포트 `12345`, ROS 네임스페이스 `/dsr01` |
| OnRobot RG2 | 컴퓨트 박스 `192.168.1.1`, Modbus TCP `502`, 장치 ID `65` |
| 공구와 TCP | 활성 TCP `GripperDA_v1`, 로컬 Z 오프셋 208 mm. 실제 공구의 질량·무게중심과 제어기 설정 대조 |
| 작업 공간 | 사용자 홈, 투입대, 검사판, 펜 거치대, 분류함 좌표와 접근·복귀 경로 확인. 빈 그리퍼와 작업 영역 내 사람·장애물 유무 확인 |
| 하중 보정 | 같은 장비·공구·자세에서만 팀 보정값 사용. 변경 시 [인양 하중 보정](ws_cobot1/src/seat_motion/GRIP_WEIGHT.md) 절차로 재측정 |

> 드라이버 연결 시 로봇 제어 모드가 바뀔 수 있습니다. 숙련된 작업자가 현장 안전 절차에 따라 비상정지 장치와 작업 영역을 확인한 뒤 연결하세요. **작업 시작·홈 복귀·리셋은 실제 움직임을 유발할 수 있습니다.** 교시되지 않은 설비에서 아래 명령으로 시험 운전하지 마세요.

### 5.2 새 터미널마다 공통 환경 설정

**터미널 A, B, C에서 각각** 아래 블록을 먼저 실행하세요. 기본 경로가 다르면 첫 줄만 수정합니다. 개인 셸 별칭은 필요 없습니다.

```bash
export D1_ROOT="$HOME/ws_cobot1_pjt"
cd "$D1_ROOT"
source /opt/ros/jazzy/setup.bash
source "$D1_ROOT/ws_dsr/install/local_setup.bash"
source "$D1_ROOT/ws_cobot1/install/local_setup.bash"
export PYTHONPATH="$HOME/.venvs/d1-rg2/lib/python3.12/site-packages:${PYTHONPATH:-}"
export ROS_DOMAIN_ID=52
export ROS_HOME="$HOME/.ros_cobot_real"
export SEAT_HMI_DIR="$HOME/.seat_hmi"
mkdir -p "$ROS_HOME"
```

`52`는 실행 기록 도구의 기본 도메인입니다. 현장에서 다른 번호를 쓰면 모든 터미널과 참여 PC에 동일하게 적용하세요. 기록 도구는 도메인 77을 거부합니다. 별도의 DDS Discovery Server를 사용 중이면 모든 참여 PC의 서버 주소와 서버 가동 상태도 확인하세요.

### 5.3 터미널 A · 로봇과 RG2 드라이버

```bash
ping -c 2 192.168.1.100
ping -c 2 192.168.1.1
ros2 launch m0609_rg2_bringup bringup.launch.py mode:=real host:=192.168.1.100
```

드라이버를 계속 실행해 둡니다. 로봇 IP는 `host`로 지정합니다. 그리퍼 주소를 바꾸면 서브모듈의 `rg2/m0609_rg2_bringup/launch/bringup.launch.py` 안의 `/onrobot/ip`와 통합 launch의 `rg2_ip`를 함께 맞추고 드라이버를 다시 빌드하세요.

### 5.4 터미널 B · 수신 확인 후 셀 실행

```bash
ros2 service list | grep -E '/onrobot/sendCommand|/dsr01/dsr_controller2/system/get_robot_state'
ros2 topic echo /rt_topic/seat_probe --once --qos-reliability best_effort
ros2 topic hz /rt_topic/seat_probe
```

두 서비스와 시각·높이·힘 세 값이 보여야 합니다. 수 초 동안 약 100 Hz로 갱신되는지 확인한 뒤 **터미널 B에서만 Ctrl+C**로 주기 조회를 끝냅니다. 데이터가 없으면 자동 운전을 시작하지 마세요.

아래 두 실행 방법 중 **하나만** 선택하세요. 둘 다 HMI까지 실행하므로 별도의 `ui_bridge`를 중복 실행하지 않습니다.

**일반 실행** — 검사 JSON을 사용자 홈 아래 별도 폴더에 저장합니다.

```bash
mkdir -p "$HOME/d1-results/scans"
ros2 launch seat_task cell.launch.py mode:=real scan_method:=dense \
  rg2_ip:=192.168.1.1 scan_dir:="$HOME/d1-results/scans"
```

**기록 포함 실행** — 동일한 통합 launch에 rosbag, 로그, 공정 보고서를 추가합니다. 기록 폴더에는 Git 변경 내역과 미추적 파일 사본도 포함되므로 외부 공유 전에 확인하세요.

```bash
export CELL_RUNS="$HOME/d1-results/cell_runs"
"$D1_ROOT/ws_cobot1/tools/cell_run.sh" real scan_method:=dense
```

### 5.5 터미널 C · 시작 전 점검과 운전

```bash
ros2 action list | grep -E '^/(motion|inspection)/'
ros2 service call /motion_server/check_weight_ready std_srvs/srv/Trigger '{}'
ros2 topic echo /cell/state --once
```

1. `/motion/home`, `/motion/load`, `/inspection/inspect`, `/motion/mark`, `/motion/unload`가 표시되고 준비 상태 서비스가 `success=True`인지 확인합니다. 이 서비스는 보정 파일과 센서 준비 여부를 검사하며 실제 기구 배치까지 검증하지 않습니다.
2. 보정값은 `~/.ros_cobot_real/grip_weight.json`이 우선이며 기본 로컬 파일이 없으면 [패키지 값](ws_cobot1/src/seat_motion/config/grip_weight.json)을 사용합니다. 재보정이 필요하면 자동 운전을 멈추고 모션 서버가 유휴 상태일 때 같은 계정에서 `ros2 run seat_motion calibrate_weight`를 실행합니다. [보정 절차](ws_cobot1/src/seat_motion/GRIP_WEIGHT.md)에 따라 세 자세 각각의 빈 그리퍼와 120 g 시료를 준비합니다. 도메인 번호는 위 공통 설정을 유지하세요.
3. HMI에서 **admin / 0000**으로 로그인하고 대기 상태에서 실제 시트가 놓인 투입 칸을 선택합니다. 현장 점검이 끝난 뒤 **작업 시작**을 누릅니다.
4. 진행 중에는 `/inspection/point`에서 측정점을, 검사 직후에는 `/inspection/judged`에서 판정을, 마킹·배출 후에는 `/inspection/result`에서 결과를 확인합니다.
5. 종료 시 작업을 완료하고 로봇 정지 및 파지물 상태를 확인합니다. 터미널 B에서 Ctrl+C로 셀을 종료하고 보고서 저장이 끝나면 터미널 A의 드라이버를 종료합니다. 긴급 상황에서는 현장 비상정지 절차를 따르세요.

## 6. 결과 확인과 판정 기준

| 항목 | 위 명령으로 실행한 경우의 위치 |
|---|---|
| 실기 HMI 이력과 히트맵 | `~/.seat_hmi/history.db`, `~/.seat_hmi/heatmaps/` |
| 데모 이력 | `~/.seat_hmi_demo/` |
| 일반 실행 원시 곡선과 판정 | `~/d1-results/scans/dense_*_item*.json`, `*_judge.json` |
| 기록 포함 실행 | `~/d1-results/cell_runs/<실행 시각>/` 아래 `scans/`, `bag/`, `cell.log`, `report/` |

`scan_dir`를 생략하면 [seat_scan.yaml](ws_cobot1/src/seat_inspection/config/seat_scan.yaml)의 개발 PC 기준 출력 경로가 사용됩니다. 기록과 데모 이력을 분리하려면 위 예시의 환경 변수를 유지하세요.

### 121점 Dense 검사

닫힌 RG2로 24 mm 간격의 11×11 격자를 지그재그로 누릅니다. 44·66·88점 뒤에 시트를 다시 정렬합니다. 접촉 후 5~14 mm에서 3 mm마다 증가한 힘을 0.5 mm 간격으로 비교하고, 내부와 외곽을 나눠 같은 시편의 구간별 중앙값 대비 무른 정도를 구합니다.

가로·세로·대각선 이웃의 **평균 무른 정도가 18% 이상이고 각 점이 10% 이상**이면 해당 쌍을 기공 후보로 잡습니다. 공통 점이 있는 쌍을 묶고 무른 정도로 가중한 중심 좌표를 계산합니다. 크기는 격자에서 관찰된 범위로 구분하며 실제 직경이나 깊이를 직접 재지 않습니다.

| 등급 | 기준 | 마킹 |
|---|---|---|
| MANUAL | 유효점 97개 미만 또는 측정 실패 후 복구 성공 | 수동 확인 |
| PASS | 기공 없음 | 없음 |
| REWORK | 작은 기공만 존재, 개수 무관 | 각 작은 기공에 △ |
| FAIL | 한 영역이 5점 이상이거나 4행 또는 4열 이상에 걸친 큰 기공이 하나 이상 | 큰 기공에 ×, 작은 기공에 △ |

정지 명령이나 홈 복귀 실패는 별도의 중단 경로로 처리됩니다. 검사 중 HMI의 2D 강성 지도는 최대 힘을 압입 깊이로 나눈 값과 갱신 중인 그룹 중앙값을 사용합니다. 이미 측정한 칸의 색도 바뀔 수 있으며 최종 판정은 전체 곡선 비교 결과를 따릅니다.

## 7. 문제 해결

| 증상 | 확인 순서 |
|---|---|
| `ws_dsr/src`가 비어 있음 | 저장소 루트에서 `git submodule update --init --recursive` 실행. 접근 권한과 서브모듈 상태 확인 |
| `Package not found` 또는 `setup.bash` 없음 | 빌드 마지막의 실패 패키지 확인 → 4.3 순서로 다시 빌드 → 새 터미널에서 5.2 실행. 데모는 3절 전용 환경 사용 |
| `ModuleNotFoundError: pymodbus` 또는 `DR_init` | 4.1의 전용 Python 경로와 드라이버 빌드 확인. `python3 -c 'import pymodbus, DR_init, dsr_msgs2, onrobot_rg_msgs'` 실행 |
| 노드나 서비스가 보이지 않음 | 양쪽 `ROS_DOMAIN_ID`와 `ROS_DISCOVERY_SERVER` 설정, 제어기 IP 및 드라이버 로그 확인. 같은 도메인에서 `ros2 node list`로 확인 |
| `No fresh RT data` 또는 `stale RT data` | 5.4의 RT 수신 확인. 토픽이 없으면 패치 적용·드라이버 재빌드·재시작 확인. 토픽이 정상이라면 같은 시각의 rosbag과 검사 로그 비교 |
| `EX-13` 또는 하중 준비 실패 | RT 수신과 로컬 보정 파일 확인. 작업자가 실제 파지물 상태를 확인한 뒤 재보정. 준비 서비스 성공 전에 작업 시작 금지 |
| 웹 화면만 열리지 않음 | HMI 터미널의 Flask 오류와 8080 포트 점유 확인. 데모는 `SEAT_WEB_PORT=8081`, 통합 launch는 `web_port:=8081`로 변경 가능 |
| 가상 모드에서 투입·배출이 되지 않음 | `mode:=virtual`은 외부 에뮬레이터를 사용하는 별도 모드이며 실물 투입·배출 액션이 비활성화됨. 전체 흐름 시연에는 3절 사용 |

## 8. 소스와 문서

| 경로 | 역할 |
|---|---|
| [seat_task](ws_cobot1/src/seat_task/) | [통합 launch](ws_cobot1/src/seat_task/launch/cell.launch.py), 작업 순서·중단·재개·알람 관리 |
| [seat_interfaces](ws_cobot1/src/seat_interfaces/) | 메시지 5개, 액션 5개, 서비스 1개 정의 |
| [seat_motion](ws_cobot1/src/seat_motion/) | 투입·정렬·홈·배출, 인양 확인, 펜 마킹 |
| [seat_inspection](ws_cobot1/src/seat_inspection/) | [검사 서버](ws_cobot1/src/seat_inspection/seat_inspection/inspect_server.py), [Dense 측정과 판정](ws_cobot1/src/seat_inspection/seat_inspection/dense.py), RT 수신 |
| [seat_ui](ws_cobot1/src/seat_ui/README.md) | PyQt HMI, SQLite 이력, Flask 웹 화면, 모의 시연 |
| [seat_test](ws_cobot1/src/seat_test/) | 호환 진입점과 테스트용 예약 코드. 통합 실행에서 미사용 |
| [tools](ws_cobot1/tools/) | RT 패치, 실행 기록, 보고서, 하중 보정 도구 |
| [archive](archive/) | 초기 실습 코드. `COLCON_IGNORE`로 빌드에서 제외 |

- [프로젝트 기획서](<docs/D-1 시트 쿠션 검사 셀 프로젝트 기획서.docx>)
- [팀원별 통합 계약서](<docs/D-1 통합 계약서(팀원별).docx>)
- [검사 알고리즘 상세](<docs/D-1 검사 알고리즘 변경사항.md>)
- [두산 드라이버 원본 안내](https://github.com/ahnisinc/cobot_rg2/blob/4d5657f36a160eedb533ab1c975cd8a30c3e53b2/README.md)
