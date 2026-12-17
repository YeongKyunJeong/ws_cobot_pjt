# inspect_server가 누르는 점마다 /inspection/point로 바로 낸다. 화면은 이걸로 실시간 히트맵을 그린다.
# 측정 단계
uint8 PRESS27=0     # 27점 스캔 → 의심점 찾기
uint8 CHECK9=1      # 의심점마다 30×24mm 3×3 (RG2 끝면 30×20mm, 중앙은 PRESS27 값 재사용, 8점 추가).
                    # 힘 · 일 지표가 둘 다 기준을 넘으면 이상(ANOMALY). 이상이면 가장 이상한 방향으로 3점 1회 확장
uint8 DETAIL=2      # 안 씀 (뺐다)
uint8 CURVE=3       # 안 씀 (뺐다)
uint8 FINGER=0
uint8 INDENTER=1
uint32  item_id
uint8   kind            # 측정 단계 (지금은 PRESS27 / CHECK9)
int16   point_idx       # PRESS27은 1~27 (점 번호표), 그 외 -1
uint8   zone            # 0 = PRESS27. CHECK9 = 출발 의심점의 PRESS27 점 번호 1~27
float32 x_mm            # 로봇 베이스 좌표 mm (27점 표: 1번 335,-97.5 … 27번 545,142.5)
float32 y_mm
float32 contact_z_mm    # 8N(contact_force_n) 접촉 높이를 "도마 위 높이"로 (= 그 점의 두께). inspect_server가 티칭 값으로 계산.
                        # board_z_mm가 없으면 상대 두께 mm (그 시트 첫 점 대비, + = 두꺼움)
float32 depth_mm        # 접촉 높이 − 판독 높이
float32 force_n         # 판독 힘
uint8   tool            # 지금 코드는 INDENTER로 채운다 (실제로 누르는 것은 RG2 손가락)
bool    ok              # false = 접촉 없음(EX-05) 또는 상한 초과(EX-06)
float32[] curve_disp_mm # 안 씀 (CURVE를 뺐다)
float32[] curve_f_n     # 안 씀 (CURVE를 뺐다)
float32 stiffness_pct     # 강성 %: 같은 시트 · 같은 그룹 중앙값 대비 (K7-22 강성), + = 단단함 (stiffness_map과 같은 뜻).
                          # inspect_server가 PRESS27 기준으로 계산해 채운다. 아직 모르면 NaN (0을 두지 말 것)
