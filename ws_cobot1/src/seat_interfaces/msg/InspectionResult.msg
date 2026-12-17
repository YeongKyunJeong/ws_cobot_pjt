uint8 PASS=0
uint8 REWORK=1
uint8 FAIL=2
uint8 MANUAL=3
uint8 NONE=0
uint8 VOID=1
uint8 SOFT=2
uint8 HARD=3
uint8 THICK=4
uint8 THIN=5
uint8 TOP=0
uint8 BOTTOM=1
uint8 UNKNOWN=2
builtin_interfaces/Time stamp      #
uint32  item_id
uint8   grade
uint8   defect_type     # 대표 결함 (2곳이면 큰 쪽). 나머지는 marks에
float32 defect_x_mm     # 로봇 베이스 좌표 mm
float32 defect_y_mm
float32 defect_d_mm     # 지금은 NaN (지름을 재지 않음)
float32 defect_depth_mm # 지금은 NaN
uint8   defect_side
float32[27] thickness_map   # mm, 점 번호 1~27 순서
float32[27] stiffness_map   # 그룹 중앙값 대비 %, + = 단단함
Mark[]  marks
float32[11] step_times      # s, 건너뛴 단계 = -1
float32 cycle_time_s
string  note            # MANUAL 사유 등
