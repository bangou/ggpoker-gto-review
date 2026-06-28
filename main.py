"""
GGPoker GTO 复盘分析软件 — 启动入口

用法：
    python main.py
"""

import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("GTO 复盘分析")
    app.setOrganizationName("GTO Review")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
