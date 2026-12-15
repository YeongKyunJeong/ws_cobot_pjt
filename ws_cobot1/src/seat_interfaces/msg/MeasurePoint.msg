uint8 SCAN=0
uint8 CONFIRM=1
uint8 PROBE=2
uint8 CURVE=3
uint8 FINGER=0
uint8 INDENTER=1
uint32  item_id
uint8   kind
int16   point_idx       # SCAN은 1~27 (점 번호표), 그 외 -1
uint8   zone            # 의심 구역 0 = 없음, 1~2
float32 x_mm            # 공칭 스펀지 좌표
float32 y_mm
float32 contact_z_mm    # 2N 접촉 높이를 "도마 위 높이"로 (= 그 점의 두께). motion_server가 티칭 값으로 계산
float32 depth_mm        # 접촉 높이 − 판독 높이
float32 force_n         # 판독 힘
uint8   tool
bool    ok              # false = 접촉 없음(EX-05) 또는 상한 초과(EX-06)
float32[] curve_disp_mm # CURVE일 때만: 변위 배열
float32[] curve_f_n     # CURVE일 때만: 힘 배열
