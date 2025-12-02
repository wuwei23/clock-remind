#!/usr/bin/env python3
"""
智能桌面日历 - 桌面半透明版本
"""

import sys
import os
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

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

    input("按回车键退出...")
    sys.exit(1)


# 设置全局异常处理
sys.excepthook = excepthook


def main():
    try:
        print("正在启动桌面半透明日历...")

        # 创建应用实例
        app = QApplication(sys.argv)

        # 设置应用属性
        app.setApplicationName("桌面日历")
        app.setApplicationVersion("1.0.0")
        app.setQuitOnLastWindowClosed(False)

        # 设置字体
        font = QFont("Microsoft YaHei", 10)
        app.setFont(font)

        print("正在导入模块...")

        # 使用新的桌面日历窗口类
        from ui.main_window import MainWindow

        print("正在创建桌面日历窗口...")
        window = MainWindow()

        print("正在显示窗口...")
        window.show()

        print("桌面背景日历启动成功！")
        print("日历将显示在桌面背景上，隐藏在其他应用底下")
        print("使用系统托盘图标控制日历显示/隐藏")

        # 运行应用
        return app.exec()

    except ImportError as e:
        print(f"导入模块失败: {e}")
        print("请确保所有必要的文件都存在")
        input("按回车键退出...")
        return 1
    except Exception as e:
        print(f"启动应用时发生严重错误: {e}")
        traceback.print_exc()
        input("按回车键退出...")
        return 1
    
    


if __name__ == "__main__":
    sys.exit(main())