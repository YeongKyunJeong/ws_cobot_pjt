"""Standalone real VR9 operator panel. Opening the window never commands motion."""
import tkinter as tk
import rclpy
from std_srvs.srv import Trigger


def main():
    rclpy.init()
    node = rclpy.create_node('vr9_operator')
    root = tk.Tk()
    root.title('VR9  ·  M0609 실물 로봇')
    status = tk.StringVar(value='서버 연결 대기')
    tk.Label(root, text='실물 로봇  /  쿠션 배치 및 정렬', font=('', 16, 'bold')).pack(pady=15)
    tk.Label(root, text='시작 전에 작업 영역과 복귀 경로를 확인하세요.\n창을 닫아도 로봇은 멈추지 않습니다.').pack()
    tk.Label(root, textvariable=status, wraplength=460, height=4).pack(padx=25)
    names = ['check_path', 'vr9_start', 'vr9_waiting', 'plate_clear']
    clients = {n: node.create_client(Trigger, '/motion_server/' + n) for n in names}
    pending = {}
    running = False
    ready = False

    def send(name):
        nonlocal running, ready
        if name in pending or not clients[name].service_is_ready():
            return
        if name == 'vr9_start':
            if running or not ready:
                return
            ready = False
            running = True
            status.set('사전 검사 및 사이클 진행 중')
        elif name == 'check_path':
            ready = False
            status.set('목표점 계산 중')
        elif name == 'plate_clear':
            clear.config(state='disabled')
            status.set('판 비움 확인 요청 중')
        pending[name] = clients[name].call_async(Trigger.Request())

    def button(title, name):
        b = tk.Button(root, text=title, width=42, pady=8, state='disabled',
                      command=lambda: send(name))
        b.pack(padx=25, pady=6)
        return b

    check = button('목표점 확인  ·  이동 없음', 'check_path')
    start = button('작업 시작  ·  실물 이동', 'vr9_start')
    clear = button('판 비움 및 작업 영역 퇴장 완료  ·  다음 쿠션 시작', 'plate_clear')

    def tick():
        nonlocal running, ready
        if not rclpy.ok():
            root.destroy()
            return
        rclpy.spin_once(node, timeout_sec=0)
        online = all(c.service_is_ready() for c in clients.values())
        if not online:
            ready = False
            clear.config(state='disabled')
        elif status.get() == '서버 연결 대기':
            send('check_path')
        for name, future in list(pending.items()):
            if not future.done():
                continue
            del pending[name]
            if future.exception():
                status.set('응답 오류 · 로봇 상태를 확인하세요.')
                ready = False
                continue
            result = future.result()
            if name == 'vr9_waiting':
                if running and online and result.success and 'plate_clear' not in pending:
                    clear.config(state='normal')
                    status.set('홈 대기 · 판을 비우고 작업 영역에서 나온 뒤 아래 버튼을 누르세요.')
                else:
                    clear.config(state='disabled')
                continue
            if name == 'check_path':
                ready = result.success and online
            elif name == 'vr9_start':
                running = False
                clear.config(state='disabled')
            status.set(result.message)
        if running and online and 'plate_clear' not in pending:
            send('vr9_waiting')
        idle = online and not running and not pending
        check.config(state='normal' if idle else 'disabled')
        start.config(state='normal' if idle and ready else 'disabled')
        root.after(150, tick)

    root.protocol('WM_DELETE_WINDOW', lambda: root.bell() if running else root.destroy())
    root.after(100, tick)
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
