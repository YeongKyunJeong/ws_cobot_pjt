uint8 STIFFNESS=0
uint8 THICKNESS=1
builtin_interfaces/Time stamp
uint32  item_id
uint8   kind            # STIFFNESS = 강성 (그룹 중앙값 대비 %) / THICKNESS = 두께 (mm)
string  format          # "png"
uint8[] data            # 다 그린 그림 (측정점 사이 보간 + 추정 원 + 표시 기호 + 색 범례)
