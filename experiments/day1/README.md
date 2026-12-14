# 1일차 타당성 시험 (experiments/day1)

기획서 3장 시험 1·2를 돌려 측정 변수(영점 주기, 접근 속도, 목표 힘, 회복 간격 등)를 확정하는 실험 코드.
ROS 패키지가 아니라 **빌드 없이 `python3 day1.py`로 바로 실행**한다. **그리퍼 끝(finger)** 으로만 측정한다 (압자는 쓰지 않음).

## 파일

| 파일 | 내용 | 고치는 사람 |
|---|---|---|
| `config.yaml` | 시험 변수: 힘·속도·상한·횟수·판정 기준·기공 정답 | 사람 |
| `poses.yaml` | 교시 좌표 (`teach`가 자동으로 씀) | teach 명령 |
| `day1.py` | 진입점 (명령 목록: `python3 day1.py -h`) | |
| `robot.py` | 두산 API 래퍼(실제/virtual) + 가짜 로봇(dry-run) + 그리퍼 | |
| `press.py` | 한 점 누르기, 접촉 높이, 착좌 확인 → **화요일 seat_motion 으로 이식** | |
| `trials.py` | t11~t110, t2_cycle | |
| `algo.py` | 경계 탐색·원 맞춤·꺾임점 (ROS 없음) → **seat_inspection 으로 이식** | |
| `report.py` | CSV → `report/report.md` + 그래프 | |
| `test_day1.py` | pytest (로봇 없이) | |
| `data/<날짜>/*.csv` | 시험 기록 (git 에 올림) | 자동 |

## 실행 준비

두산 드라이버는 저장소 밖의 빌드된 워크스페이스 `~/ws_cobot_pjt/ws_dsr` 를 쓴다
(저장소 안 `ws_dsr/install` 은 일부 파일만 있어서 실행용이 아님). `~/.bashrc` 의 alias 를 쓰면 된다.

```bash
# 터미널 1: 로봇 드라이버
sod          # = source ~/ws_cobot_pjt/ws_dsr/install/setup.bash
sodreal      # 실제 로봇 (host:=192.168.1.100)
# sodvir     # virtual (Docker 에뮬레이터 필요)

# 터미널 2: 시험
sod
cd ~/ws_cobot_pjt/ws_cobot_pjt/experiments/day1
python3 day1.py -h
```

- 컨트롤러 IP 는 `sodreal` 의 192.168.1.100 (실습실 설정). 기획서의 192.168.137.100 은 두산 기본값이다.
- 두 터미널이 서로 못 찾으면(`서비스 대기 ...` 가 계속 나오면) 두 터미널 모두 `ds_off` 후 다시 실행.
- 모든 명령은 시작 전에 요약(무엇을, 어디서, 몇 회, 예상 시간)을 보여주고 **엔터를 받아야 시작**한다.
- **Ctrl+C**: 정지 → 힘·순응 해제 → 위로 30mm 빠짐. 그때까지 기록은 CSV 로 남는다.

## 진행 순서 (3단계)

1. **dry-run** (로봇 없이, 지금 바로 가능): 모든 명령을 `--dry-run -y` 로 돌려 경로·기록·요약 확인
   ```bash
   python3 day1.py t16_repeat --dry-run
   python3 -m pytest -q
   ```
   가짜 로봇이 가상 스펀지(기공 포함)를 흉내 낸다. 기록은 `data/dryrun/` (git 제외).
2. **virtual**: bringup 을 virtual 로 띄우고 `--dry-run` 없이 실행. API 호출 순서·서비스 연결 확인용
   (가상 모드는 힘 값이 0 이나 잡음이라 접촉 감지 시험은 실패할 수 있음).
3. **실제 로봇**: 교시 → 시험. 첫 실행은 `config.yaml` 의 `speed_scale: 0.3`, `force_max: 30` 그대로.

## 교시 (teach)

```bash
python3 day1.py poses              # 필요한 좌표 목록과 빠진 것 (❌)
python3 day1.py teach sponge_origin   # 직접 교시로 옮긴 뒤 엔터 → poses.yaml 에 저장
```

오전 시험(시험 1)에 필요한 좌표: `sponge_origin`, `board_a`(작업대: t13·t19·시험 2 기준점 확인의 단단한 면)
- `sponge_origin`: ㄱ자 가이드 모서리에서 **그리퍼 끝이 스펀지 윗면에 막 닿은** 자세. 이 z 가 표면 예측 높이, 이 a·b·c 가 모든 누름 자세.
- `board_a`: 그리퍼 끝이 작업대 표면에 막 닿은 자세. z 하한은 이 z − 3mm 로 자동 설정.

오후 시험 2(`t2_cycle`)는 `poses` 에 나오는 투입대·검사대·정렬·배출·분류대 좌표를 모두 교시해야 한다.

## 시험 순서와 명령

| 순서 | 명령 | 내용 | 예상 |
|---|---|---|---|
| 오전 1 | `python3 day1.py t11_chain` | 윗면 두 점(E1·E2): 스펀지 있음 → **중간에 스펀지 치움** → 없음, 각 높이 찾기 + 20N 5회 | 10분 |
| 2 | `python3 day1.py t12_tare` | 27점 공중 힘 3회 → 영점 주기 | 10분 |
| 3 | `python3 day1.py t13_speed` | 도마·스펀지 1/2/5/10mm/s 각 5회 | 25분 |
| 4 | `python3 day1.py t14_force` | 5~25N 각 3회 (회차 사이 30초) | 15분 |
| 5 | `python3 day1.py t15_recovery` | 간격 0/5/15/30초 각 3회 | 15분 |
| 6 | `python3 day1.py t16_repeat` | 같은 점 10회 | 5분 |
| 7 | `python3 day1.py t17_scan --rep 4 --angle 90 --sheet 1` | 27점 스캔 4회 (회마다 사람이 90° 돌려 놓고 엔터). ② 는 `--sheet 2` | 회당 약 6분 |
| 오후 8 | `python3 day1.py t19_finger` | 손가락 끝: 틈 입력, 누르며 폼 끼임 10회(y/엔터), 그리퍼 열고 닫은 뒤 기준점 5N·28N 10회 | 15분 |
| 9 | `python3 day1.py t110_signal` | 시편 ③: ⓐ 거리별 ⓑ 하중 곡선 ⓒ 경계 탐색 (`--part a` 처럼 나눠서도 가능) | 40분 |
| 10 | `python3 day1.py t2_cycle --cycles 3` | 한 사이클, 단계마다 엔터 (`--auto` 는 연속) | 15분 |

- 앞 시험 결과로 `config.yaml` 을 고친 뒤 다음 시험을 한다. 예: t12 → `tare_each_point`, t13 → `approach_vel`, t14 → `target_n`.
- 반복 횟수만 바꾸려면 `--n 3`.
- 각 명령이 끝나면 터미널에 결과 요약과 판정이 바로 나온다.

## 데이터와 보고서

- 기록: `data/<날짜>/<시험>_<시각>.csv`. 컬럼 `time, test_id, tool, trial, point_id, x_mm, y_mm, z_mm, fz_n, phase, note`.
  첫 줄 `#` 에 기록 주기(sample_hz)와 그때의 주요 설정이 남는다.
  - `phase`: `air` 공중 힘, `approach` 접근, `load` 누름, `hold` 유지, `unload` 올림, `result` 한 점 결과(note 에 depth·contact_z·f_read·dt) 등
- 보고서:
  ```bash
  python3 day1.py report data/2026-12-15
  ```
  `data/2026-12-15/report/report.md` 맨 위에 **확정할 값** 표(측정 도구, 영점 주기, 접근 속도, 목표 힘, 회복 간격, 같은 점 CV, 감지 반경, 지름 보정 k, 꺾임점 사용 여부)와 근거 그래프가 나온다.
  보고서·그래프는 언제든 다시 만들 수 있어서 git 에 올리지 않는다. CSV 만 커밋한다.

## 알아 둘 것

- **누름 방식**: 기본 `press.method: velocity` = 일정 속도(`press_vel`)로 눌러 목표 힘에서 멈추고 위치를 유지한 채 판독한다. 하중 증가 속도는 직접 제어하지 않고 `press_vel × 강성`으로 정해진다(기록에 남음).
  `force`(컨트롤러 힘 제어)는 부호 확인 전까지 쓰지 않는다 (TODO).
- **기록 주기**: 힘은 `get_tool_force` 서비스를 매번 호출해서 읽어 주기가 수십 Hz 수준일 수 있다. 실제 값은 CSV 첫 줄 `sample_hz`. 부족하면 컨트롤러 실시간 토픽(`/rt_topic`, `external_tcp_force`) 검토.
- **점당 시간**: 1일차 설정(속도 30%, 5mm/s 누름)으로는 점당 10초 이상 걸려 t17 시간 판정과 t2 사이클 130초는 **FAIL 이 정상**이다. 변수를 확정한 뒤 속도를 올려 다시 잰다.
- **힘 상한 30N**: 상한에 걸려 멈추지 않도록 30N 시험은 28N 으로 한다 (`seat_check_n`).
- **TODO**: force 방식 부호 확인, t2 운반 연속 경로(블렌딩), 가장자리 짚기 오프셋 정의(손가락 끝 반경).
