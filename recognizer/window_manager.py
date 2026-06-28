"""
窗口连接管理 — 占位
"""


class WindowManager:
    """GGPoker 窗口扫描与连接管理"""

    def __init__(self):
        self.hwnd = None
        self.title = ""

    def find_window(self) -> bool:
        """扫描 GGPoker 窗口 — 暂为占位"""
        return False

    def capture_region(self, left, top, width, height):
        """截取窗口区域 — 暂为占位"""
        return None
