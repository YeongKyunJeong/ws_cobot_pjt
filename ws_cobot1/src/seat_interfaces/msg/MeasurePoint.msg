# inspection_node가 누르는 점마다 /inspection/point로 바로 낸다. 화면은 이걸로 실시간 히트맵을 그린다.
# 측정 단계
uint8 PRESS27=0     # 27점 스캔 → 의심점 찾기
uint8 CHECK9=1      # 의심점마다 따로 15mm 3×3 (중앙은 PRESS27 값 재사용, 8점 추가). 최대 편차 점이 외곽이면
                    # 그 점 중심으로 1회 확장 (겹치는 점 재사용). 최종 최대 편차 점 = DETAIL 시작점
uint8 DETAIL=2      # 최대 편차 점에서 4방향 이분 탐색 → 경계 4점 → 중심 · 지름
uint8 CURVE=3       # 중심을 0→25N으로 → 하중 곡선 → 깊이
uint8 FINGER=0
uint8 INDENTER=1
uint32  item_id
uint8   kind            # 측정 단계 (PRESS27 / CHECK9 / DETAIL / CURVE)
int16   point_idx       # PRESS27은 1~27 (점 번호표), 그 외 -1
uint8   zone            # 0 = PRESS27. CHECK9(확장 포함) · DETAIL · CURVE = 출발 의심점의 PRESS27 점 번호 1~27
float32 x_mm            # 로봇 베이스 좌표 mm (27점 표: 1번 335,-97.5 … 27번 545,142.5)
float32 y_mm
float32 contact_z_mm    # 2N 접촉 높이를 "도마 위 높이"로 (= 그 점의 두께). inspection_node가 티칭 값으로 계산
float32 depth_mm        # 접촉 높이 − 판독 높이
float32 force_n         # 판독 힘
uint8   tool            # 지금은 INDENTER (나사 끝 + 100원 동전)
bool    ok              # false = 접촉 없음(EX-05) 또는 상한 초과(EX-06)
float32[] curve_disp_mm # CURVE일 때만: 변위 배열
float32[] curve_f_n     # CURVE일 때만: 힘 배열
float32 stiffness_pct     # 강성 %: 같은 시트 · 같은 그룹 깊이 중앙값 대비, + = 단단함 (stiffness_map과 같은 뜻).
                          # inspection_node가 그때까지 잰 값으로 계산해 꼭 채운다. 아직 모르면 NaN (0을 두지 말 것)
