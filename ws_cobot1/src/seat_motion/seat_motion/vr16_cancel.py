"""Cancel a pick_align cycle, including one started from a ROS service call."""
import tkinter as tk

import rclpy
from std_srvs.srv import Trigger


def main():
    root = tk.Tk()
    root.title('VR16 · 쿠션 작업 취소')
    rclpy.init()
    node = rclpy.create_node('vr16_cancel_panel')
    client = node.create_client(Trigger, '/motion_server/cancel')
    status = tk.StringVar(value='서버 연결 대기')
    pending = None

    def cancel():
        nonlocal pending
        if pending is None and client.service_is_ready():
            button.config(state='disabled')
            status.set('취소 요청 전송 중')
            pending = client.call_async(Trigger.Request())

    def poll():
        nonlocal pending
        if not rclpy.ok():
            root.destroy()
            return
        rclpy.spin_once(node, timeout_sec=0)
        if pending is not None and pending.done():
            status.set('응답 오류 · 취소 여부 미확인' if pending.exception()
                       else pending.result().message)
            pending = None
        online = client.service_is_ready()
        if online and status.get() == '서버 연결 대기':
            status.set('서버 연결됨')
        if not online and pending is None:
            status.set('서버 연결 대기')
        button.config(state='normal' if online and pending is None else 'disabled')
        root.after(80, poll)

    tk.Label(root, text='현재 명령이 끝난 뒤 다음 동작을 막습니다.\n비상정지 기능이 아닙니다. 창을 닫아도 작업은 계속됩니다.').pack(padx=18, pady=12)
    button = tk.Button(root, text='픽업 사이클 취소', command=cancel, state='disabled',
                       font=('', 16, 'bold'), width=24, pady=10)
    button.pack(padx=18)
    tk.Label(root, textvariable=status, wraplength=380, height=3).pack()
    root.after(80, poll)
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
