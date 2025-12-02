#!/usr/bin/env python3
"""
智能桌面日历 - 调试版本
"""

import sys
import os
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from PyQt6.QtCore import pyqtRemoveInputHook

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)


def excepthook(exc_type, exc_value, exc_tb):
    """全局异常处理"""
    tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print("发生未捕获的异常:")
    print(tb)

    # 将错误信息写入文件
    with open("error_log.txt", "w", encoding="utf-8") as f:
        f.write(tb)

    # 正常退出
    sys.exit(1)


# 设置全局异常处理
sys.excepthook = excepthook


def main():
    try:
        # 创建应用实例
        app = QApplication(sys.argv)

        # 设置应用属性
        app.setApplicationName("智能桌面日历")
        app.setApplicationVersion("1.0.0")
        app.setQuitOnLastWindowClosed(False)

        # 设置字体
        font = QFont("Microsoft YaHei", 10)
        app.setFont(font)

        print("正在初始化主窗口...")

        # 延迟导入，以便捕获导入错误
        from ui.main_window import MainWindow

        print("创建主窗口实例...")
        window = MainWindow()

        print("显示主窗口...")
        window.show()

        print("智能桌面日历启动成功！")

        # 运行应用
        result = app.exec()
        print(f"应用程序退出，代码: {result}")
        return result

    except Exception as e:
        print(f"启动应用时发生严重错误: {e}")
        traceback.print_exc()

        # 将错误信息写入文件
        with open("crash_log.txt", "w", encoding="utf-8") as f:
            f.write(f"严重错误: {e}\n")
            f.write(traceback.format_exc())

        input("按回车键退出...")
        return 1


if __name__ == "__main__":
    sys.exit(main())