uint8 X=0
uint8 TRI=1
uint8 O=2
uint8 PENDING=0
uint8 OK=1
uint8 SKIPPED=2
uint8   symbol
float32 x_mm        # 중심, 로봇 베이스 좌표 mm (가장 이상한 점)
float32 y_mm
float32 size_mm     # 지금은 30 고정
uint8   drawn       # PENDING / OK / SKIPPED
