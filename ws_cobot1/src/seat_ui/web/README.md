# seat_ui/web: React 화면 (운전·이력·상세)

ui_bridge의 `/ws/live`(WebSocket)와 `/api/*`(REST)만 쓴다. ROS에는 직접 붙지 않는다.
화면 설계는 기획서 6장 ⑧, 주고받는 형식은 `docs/통합_계약서.md` 참고.
`colcon`이 이 폴더를 빌드하지 않도록 `COLCON_IGNORE`를 둔다. React 빌드 결과(`dist/`)와 `node_modules/`는 git에 올리지 않는다.
