uint8 READY=0
uint8 RUNNING=1
uint8 PAUSED=2
uint8 ERROR=3
uint8 ESTOP=4
builtin_interfaces/Time stamp
uint8   step            # 0 = 대기, 1~11
string  step_name
uint8   state           # READY 대기 / RUNNING 운전 / PAUSED 일시정지 / ERROR 오류 / ESTOP 비상정지
uint32  item_id
uint8   slot            # 투입대 칸 번호
builtin_interfaces/Time step_start   # 단계 시작 시각
string  detail          # 진행 설명 (예: "PRESS27 12/27", "CHECK9 #6 …")
uint32  count_pass
uint32  count_rework
uint32  count_fail
uint32  count_manual
uint8   speed_pct       # 지금 적용 중인 동작 속도 (%). /cell/set_speed 값이 start · resume 때 적용됨
