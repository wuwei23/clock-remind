from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QSystemTrayIcon, QMenu, QApplication, QSizePolicy,
    QSplitter, QFrame, QMessageBox, QDialog, QGridLayout
)
from PyQt6.QtCore import Qt, QTimer, QDate, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QIcon, QAction, QFont, QColor, QPalette
from datetime import datetime, date, timedelta
from lunarcalendar import Converter, Solar
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import DatabaseManager
from core.task_manager import TaskManager
from ui.task_editor import TaskEditor


class MainWindow(QMainWindow):
    """桌面半透明日历窗口"""

    def __init__(self):
        super().__init__()

        # 初始化数据库和任务管理器
        self.db = DatabaseManager()
        self.task_manager = TaskManager(self.db)
        self.current_date = date.today()

        # 设置窗口属性 - 半透明、无边框、置顶
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnBottomHint |  # 保持在底层
            Qt.WindowType.Tool |
            Qt.WindowType.X11BypassWindowManagerHint  # 绕过窗口管理器
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 初始化UI
        self.init_ui()
        self.init_tray()

        # 加载任务
        QTimer.singleShot(100, self.load_tasks)

    def init_ui(self):
        """初始化用户界面 - 桌面背景式风格"""
        try:
            # 设置窗口位置和大小 - 占据整个桌面
            screen_geometry = QApplication.primaryScreen().geometry()
            self.setGeometry(0, 0, screen_geometry.width(), screen_geometry.height())

            # 中央部件 - 完全透明
            central_widget = QWidget()
            central_widget.setObjectName("CentralWidget")
            central_widget.setStyleSheet("QWidget#CentralWidget { background-color: transparent; }")
            self.setCentralWidget(central_widget)

            # 主布局 - 居中对齐
            main_layout = QVBoxLayout(central_widget)
            main_layout.setContentsMargins(50, 10, 50, 20)  # 减少上下边距
            main_layout.setSpacing(0)  # 删除间距
            main_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

            # 日历容器 - 半透明背景
            calendar_container = QWidget()
            calendar_container.setFixedWidth(int(screen_geometry.width() * 0.85))  # 增加宽度到屏幕85%
            calendar_container.setFixedHeight(int(screen_geometry.height() * 0.90))  # 增加高度到屏幕85%
            calendar_container.setStyleSheet("""
                QWidget {
                    background-color: rgba(255, 240, 245, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.2);
                    border-radius: 8px;
                    padding: 0;
                }
            """)
            calendar_layout = QVBoxLayout(calendar_container)
            calendar_layout.setContentsMargins(0, 0, 0, 0)  # 删除内边距
            calendar_layout.setSpacing(0)  # 删除空隙高度

            # 顶部控制栏 - 轻微半透明
            control_widget = QWidget()
            control_widget.setFixedHeight(40)  # 恢复高度
            control_widget.setStyleSheet("""
                QWidget {
                    background-color: rgba(255, 228, 225, 0.5);
                    padding: 0;
                    margin: 0;
                    border: none;
                }
            """)
            control_layout = QHBoxLayout(control_widget)
            control_layout.setContentsMargins(10, 0, 10, 0)  # 保持左右内边距，删除上下内边距
            control_layout.setSpacing(5)  # 保持按钮间距
            control_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)  # 垂直居中

            # 月份导航
            nav_layout = QHBoxLayout()
            nav_layout.setSpacing(5)  # 保持按钮间距

            self.prev_month_btn = QPushButton("‹")
            self.prev_month_btn.setFixedSize(30, 30)  # 恢复按钮大小
            self.prev_month_btn.clicked.connect(self.prev_month)
            self.prev_month_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    border-radius: 15px;
                    font-weight: bold;
                    color: #666666;
                    margin: 0;
                    padding: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.5);
                }
            """)

            self.month_label = QLabel()
            self.month_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))  # 恢复字体大小
            self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.month_label.setStyleSheet("color: #555555; background-color: transparent; margin: 0; padding: 0;")

            self.next_month_btn = QPushButton("›")
            self.next_month_btn.setFixedSize(30, 30)  # 恢复按钮大小
            self.next_month_btn.clicked.connect(self.next_month)
            self.next_month_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    border-radius: 15px;
                    font-weight: bold;
                    color: #666666;
                    margin: 0;
                    padding: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.5);
                }
            """)

            nav_layout.addWidget(self.prev_month_btn)
            nav_layout.addWidget(self.month_label, 1)
            nav_layout.addWidget(self.next_month_btn)

            control_layout.addLayout(nav_layout)

            # 新建任务按钮
            self.new_task_btn = QPushButton("+ 新建任务")
            self.new_task_btn.clicked.connect(self.show_task_editor)
            self.new_task_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 182, 193, 0.6);
                    color: #555555;
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-weight: bold;
                    margin: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.8);
                }
            """)
            control_layout.addWidget(self.new_task_btn)
            
            # 任务流转按钮
            self.transfer_tasks_btn = QPushButton("任务流转")
            self.transfer_tasks_btn.clicked.connect(self.transfer_yesterday_tasks)
            self.transfer_tasks_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 182, 193, 0.6);
                    color: #555555;
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-weight: bold;
                    margin: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.8);
                }
            """)
            control_layout.addWidget(self.transfer_tasks_btn)

            # 今天按钮
            self.today_btn = QPushButton("今天")
            self.today_btn.clicked.connect(self.go_to_today)
            self.today_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 3px 8px;
                    border-radius: 4px;
                    color: #666666;
                    margin: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.5);
                }
            """)
            control_layout.addWidget(self.today_btn)

            # 隐藏按钮 - 临时隐藏日历
            self.hide_btn = QPushButton("隐藏")
            self.hide_btn.clicked.connect(self.toggle_visibility)
            self.hide_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 3px 8px;
                    border-radius: 4px;
                    color: #666666;
                    margin: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.5);
                }
            """)
            control_layout.addWidget(self.hide_btn)

            # 关闭按钮 - 关闭应用程序
            self.close_btn = QPushButton("关闭")
            self.close_btn.clicked.connect(self.safe_quit)
            self.close_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 107, 107, 0.6);
                    color: white;
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-weight: bold;
                    margin: 0;
                }
                QPushButton:hover {
                    background-color: rgba(255, 107, 107, 0.8);
                }
            """)
            control_layout.addWidget(self.close_btn)

            calendar_layout.addWidget(control_widget)

            # 星期标题 - 轻微半透明
            weekdays_widget = QWidget()
            weekdays_widget.setFixedHeight(30)  # 恢复高度
            weekdays_widget.setStyleSheet("""
                QWidget {
                    background-color: rgba(255, 182, 193, 0.2);
                    padding: 0;
                    margin: 0;
                    border: none;
                }
            """)
            weekdays_layout = QHBoxLayout(weekdays_widget)
            weekdays_layout.setContentsMargins(0, 0, 0, 0)
            weekdays_layout.setSpacing(0)  # 删除间距
            weekdays_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)  # 垂直居中
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

            for day in weekdays:
                day_label = QLabel(day)
                day_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
                day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                day_label.setStyleSheet("color: #666666; background-color: transparent;")
                weekdays_layout.addWidget(day_label)

            calendar_layout.addWidget(weekdays_widget)

            # 日历网格
            self.calendar_grid = QGridLayout()
            self.calendar_grid.setSpacing(1)
            calendar_layout.addLayout(self.calendar_grid, 1)  # 设置伸展因子为1，让日历网格占据更多空间

            main_layout.addWidget(calendar_container)

            # 更新月份显示
            self.update_month_display()

            print("桌面背景式日历UI初始化完成")

        except Exception as e:
            print(f"UI初始化失败: {e}")
            self.show_error_message("初始化错误", f"UI初始化失败: {e}")
            raise

    def update_month_display(self):
        """更新月份显示和日历网格"""
        try:
            # 更新月份标签
            self.month_label.setText(f"{self.current_date.year}年{self.current_date.month}月")

            # 清空日历网格
            for i in reversed(range(self.calendar_grid.count())):
                widget = self.calendar_grid.itemAt(i).widget()
                if widget:
                    widget.deleteLater()

            # 计算月份的第一天
            first_day = date(self.current_date.year, self.current_date.month, 1)
            
            # 找到起始日期：当前月份第一天之前的第一个周一
            # 这样日历就会从周一开始显示，与新的星期标题顺序对应
            start_date = first_day
            # weekday()返回0=周一, 1=周二, ..., 6=周日
            while start_date.weekday() != 0:  # 找到第一个周一
                start_date -= timedelta(days=1)
            
            # 填充5周，35天，减少一行
            for i in range(35):
                current_date = start_date + timedelta(days=i)
                
                # 计算行
                row = i // 7
                
                # 计算列索引
                # 列顺序已调整为：0=周一, 1=周二, 2=周三, 3=周四, 4=周五, 5=周六, 6=周日
                current_weekday = current_date.weekday()
                
                # 直接映射：
                # 周一(0) -> 0
                # 周二(1) -> 1
                # 周三(2) -> 2
                # 周四(3) -> 3
                # 周五(4) -> 4
                # 周六(5) -> 5
                # 周日(6) -> 6
                col = current_weekday
                
                day_widget = self.create_day_widget(current_date)
                self.calendar_grid.addWidget(day_widget, row, col)

        except Exception as e:
            print(f"更新月份显示时发生错误: {e}")

    def create_day_widget(self, day_date):
        """创建日期小部件 - 完全透明无边框"""
        # 创建一个容器，设置透明背景
        day_widget = QWidget()
        day_widget.setMinimumHeight(140)  # 增加行高
        day_widget.setMaximumHeight(180)  # 增加行高

        # 根据日期类型设置不同的透明度
        if day_date.month == self.current_date.month:
            if day_date == date.today():
                # 今天 - 使用轻微背景色
                day_widget.setStyleSheet("""
                    QWidget {
                        background-color: rgba(255, 182, 193, 0.3);
                        margin: 1px;
                        border: none;
                    }
                    QWidget:hover {
                        background-color: rgba(255, 182, 193, 0.5);
                    }
                """)
            else:
                # 当月其他日期 - 轻微背景色
                day_widget.setStyleSheet("""
                    QWidget {
                        background-color: rgba(255, 240, 245, 0.4);
                        margin: 1px;
                        border: none;
                    }
                    QWidget:hover {
                        background-color: rgba(255, 240, 245, 0.6);
                    }
                """)
        else:
            # 非当前月份日期 - 更透明
            day_widget.setStyleSheet("""
                QWidget {
                    background-color: rgba(255, 250, 250, 0.2);
                    margin: 1px;
                    border: none;
                }
                QWidget:hover {
                    background-color: rgba(255, 250, 250, 0.4);
                }
            """)

        # 日期布局
        layout = QVBoxLayout(day_widget)
        layout.setContentsMargins(3, 3, 3, 3)  # 保持内边距，确保内容有空间
        layout.setSpacing(1)  # 保持小间距，确保内容清晰

        # 日期标签容器，用于显示公历和农历日期
        date_container = QWidget()
        date_container.setStyleSheet("background-color: transparent; margin: 0; padding: 0;")
        date_container_layout = QHBoxLayout(date_container)  # 使用水平布局，将公历和农历放在一行
        date_container_layout.setContentsMargins(0, 0, 0, 0)
        date_container_layout.setSpacing(2)  # 减小间距
        
        # 公历日期标签
        date_label = QLabel(str(day_date.day))
        date_font = QFont("Microsoft YaHei", 12)  # 统一字体大小为12号

        if day_date.month != self.current_date.month:
            # 非当前月份日期 - 浅灰色
            date_label.setStyleSheet("color: #AAAAAA; background-color: transparent; font-weight: normal;")
            date_font.setWeight(QFont.Weight.Normal)
        elif day_date == date.today():
            # 今天 - 深蓝色粗体
            date_label.setStyleSheet("color: #4A90E2; background-color: transparent; font-weight: bold;")
            date_font.setWeight(QFont.Weight.Bold)
        else:
            # 当前月份其他日期 - 正常深灰色
            date_label.setStyleSheet("color: #555555; background-color: transparent; font-weight: normal;")
            date_font.setWeight(QFont.Weight.Normal)

        date_label.setFont(date_font)
        date_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        date_container_layout.addWidget(date_label)
        
        # 农历日期标签
        try:
            # 将公历日期转换为农历日期
            solar_date = Solar(day_date.year, day_date.month, day_date.day)
            lunar_date = Converter.Solar2Lunar(solar_date)
            
            # 格式化农历日期，例如："十月十三"
            lunar_str = f"{lunar_date.month}月{lunar_date.day}"
            # 如果是闰月，添加"闰"字
            if lunar_date.isleap:
                lunar_str = f"闰{lunar_str}"
            
            lunar_label = QLabel(lunar_str)
            lunar_font = QFont("Microsoft YaHei", 12)  # 统一字体大小为12号
            
            # 设置农历日期的样式，颜色稍浅
            if day_date.month != self.current_date.month:
                lunar_label.setStyleSheet("color: #CCCCCC; background-color: transparent;")
            else:
                lunar_label.setStyleSheet("color: #888888; background-color: transparent;")
            
            lunar_label.setFont(lunar_font)
            lunar_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            date_container_layout.addWidget(lunar_label)
        except Exception as e:
            # 如果转换失败，不显示农历日期
            print(f"农历转换失败: {e}")
        
        layout.addWidget(date_container)

        # 获取当天的任务
        tasks = self.task_manager.get_tasks_for_date(day_date)

        # 显示任务 - 完全透明无边框
        if tasks:
            # 显示所有任务，包括完成和未完成的
            all_tasks = tasks

            for task in all_tasks[:8]:  # 最多显示4个任务
                task_label = QLabel(f"• {task['title']}")
                task_label.setFont(QFont("Microsoft YaHei", 8))
                task_label.setWordWrap(True)

                # 使用任务的自定义颜色，完全透明背景
                text_color = task.get('color', '#333333')
                
                # 设置任务标签可点击
                task_label.setCursor(Qt.CursorShape.PointingHandCursor)
                
                # 根据任务完成状态设置样式
                if task.get('completed', False):
                    # 完成的任务 - 添加横线划去效果和字体变淡
                    if text_color.startswith('#'):
                        # 十六进制颜色转rgba
                        r = int(text_color[1:3], 16)
                        g = int(text_color[3:5], 16)
                        b = int(text_color[5:7], 16)
                        rgba_color = f"rgba({r}, {g}, {b}, 0.7)"
                    else:
                        rgba_color = text_color
                    
                    # 简化样式表，只保留核心样式
                    task_label.setStyleSheet(
                        f"color: {rgba_color}; "
                        "background-color: transparent; "
                        "margin: 0; "
                        "padding: 0; "
                        "border: none; "
                        "text-decoration: line-through;"
                    )
                else:
                    # 未完成的任务 - 正常样式
                    task_label.setStyleSheet(
                        f"color: {text_color}; "
                        "background-color: transparent; "
                        "margin: 0; "
                        "padding: 0; "
                        "border: none;"
                    )

                # 为任务标签添加点击事件，传递当前日期
                task_label.mousePressEvent = lambda event, t=task, d=day_date: self.on_task_clicked(t, event, d)

                layout.addWidget(task_label)

            # 如果还有更多任务，显示省略号
            if len(all_tasks) > 4:
                more_label = QLabel("...")
                more_label.setFont(QFont("Microsoft YaHei", 7))
                more_label.setStyleSheet("color: #999999; background-color: transparent; border: none;")
                layout.addWidget(more_label)

        layout.addStretch()

        # 添加点击事件 - 点击日期格子空白处可以创建新任务
        day_widget.mousePressEvent = lambda event, d=day_date: self.on_day_clicked(d, event)

        return day_widget

    def get_last_day_of_month(self, year, month):
        """获取月份的最后一天"""
        if month == 12:
            return date(year, 12, 31)
        else:
            return date(year, month + 1, 1) - timedelta(days=1)

    def prev_month(self):
        """上个月"""
        if self.current_date.month == 1:
            self.current_date = date(self.current_date.year - 1, 12, 1)
        else:
            self.current_date = date(self.current_date.year, self.current_date.month - 1, 1)
        self.update_month_display()

    def next_month(self):
        """下个月"""
        if self.current_date.month == 12:
            self.current_date = date(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = date(self.current_date.year, self.current_date.month + 1, 1)
        self.update_month_display()

    def init_tray(self):
        """初始化系统托盘"""
        try:
            if QSystemTrayIcon.isSystemTrayAvailable():
                self.tray_icon = QSystemTrayIcon(self)
                self.tray_icon.setToolTip("桌面背景日历")

                tray_menu = QMenu()

                show_action = QAction("显示日历", self)
                show_action.triggered.connect(self.show_calendar)
                tray_menu.addAction(show_action)

                hide_action = QAction("隐藏日历", self)
                hide_action.triggered.connect(self.hide_calendar)
                tray_menu.addAction(hide_action)

                tray_menu.addSeparator()

                always_on_bottom_action = QAction("保持在底层", self)
                always_on_bottom_action.setCheckable(True)
                always_on_bottom_action.setChecked(True)
                always_on_bottom_action.triggered.connect(self.toggle_always_on_bottom)
                tray_menu.addAction(always_on_bottom_action)

                tray_menu.addSeparator()

                exit_action = QAction("退出", self)
                exit_action.triggered.connect(self.safe_quit)
                tray_menu.addAction(exit_action)

                self.tray_icon.setContextMenu(tray_menu)
                self.tray_icon.activated.connect(self.on_tray_activated)
                self.tray_icon.show()

                print("系统托盘初始化成功")
        except Exception as e:
            print(f"系统托盘初始化失败: {e}")

    def show_calendar(self):
        """显示日历"""
        self.show()
        # 确保日历保持在底层
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnBottomHint |
            Qt.WindowType.Tool |
            Qt.WindowType.X11BypassWindowManagerHint
        )
        self.show()

    def hide_calendar(self):
        """隐藏日历"""
        self.hide()

    def toggle_always_on_bottom(self, checked):
        """切换是否保持在底层"""
        if checked:
            # 设置为保持在底层
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.WindowStaysOnBottomHint |
                Qt.WindowType.Tool |
                Qt.WindowType.X11BypassWindowManagerHint
            )
        else:
            # 设置为正常窗口
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.Tool
            )
        self.show()

    def toggle_visibility(self):
        """切换窗口可见性"""
        if self.isVisible():
            self.hide()
        else:
            self.show()

    def go_to_today(self):
        """回到今天"""
        self.current_date = date.today()
        self.update_month_display()

    def safe_quit(self):
        """安全退出"""
        try:
            QApplication.quit()
        except Exception as e:
            print(f"退出时发生错误: {e}")
            os._exit(1)

    def load_tasks(self):
        """加载任务并更新显示"""
        try:
            self.update_month_display()
        except Exception as e:
            print(f"加载任务时发生错误: {e}")

    def show_task_editor(self, task_data=None):
        """显示任务编辑器"""
        try:
            # 确保 task_data 包含必要的字段
            if task_data is None:
                task_data = {}

            editor = TaskEditor(task_data, self)
            if editor.exec() == QDialog.DialogCode.Accepted:
                new_task_data = editor.get_task_data()

                if new_task_data is None:
                    self.show_warning_message("输入错误", "任务标题不能为空！")
                    return

                success = False
                # 检查是否有 id 字段来判断是编辑还是新建
                if task_data and 'id' in task_data:  # 编辑现有任务
                    success = self.db.update_task(task_data['id'], new_task_data)
                else:  # 新建任务
                    task_id = self.db.add_task(new_task_data)
                    success = task_id is not None

                if success:
                    # 延迟刷新，避免递归调用栈溢出
                    QTimer.singleShot(100, self.load_tasks)
                else:
                    self.show_error_message("保存失败", "无法保存任务到数据库")

        except Exception as e:
            print(f"显示任务编辑器时发生错误: {e}")
            self.show_error_message("编辑器错误", str(e))

    def on_tray_activated(self, reason):
        """托盘图标激活事件"""
        try:
            if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
                self.toggle_visibility()
        except Exception as e:
            print(f"托盘激活时发生错误: {e}")

    def show_error_message(self, title, message):
        """显示错误消息"""
        try:
            QMessageBox.critical(self, title, message)
        except Exception as e:
            print(f"显示错误消息时发生错误: {e}")

    def show_warning_message(self, title, message):
        """显示警告消息"""
        try:
            QMessageBox.warning(self, title, message)
        except Exception as e:
            print(f"显示警告消息时发生错误: {e}")

    def mousePressEvent(self, event):
        """鼠标按下事件 - 支持拖动"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """鼠标移动事件 - 支持拖动"""
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, 'drag_start_position'):
            self.move(event.globalPosition().toPoint() - self.drag_start_position)
            event.accept()

    def closeEvent(self, event):
        """关闭事件"""
        try:
            if hasattr(self, 'tray_icon') and self.tray_icon.isVisible():
                self.hide()
                event.ignore()
            else:
                event.accept()
        except Exception as e:
            print(f"关闭事件处理错误: {e}")
            event.accept()

    def on_day_clicked(self, day_date, event):
        """日期格子点击事件"""
        # 检查是否点击了任务标签
        if event.button() == Qt.MouseButton.LeftButton:
            # 获取点击的部件
            clicked_widget = self.childAt(event.globalPosition().toPoint())

            # 如果点击的是任务标签，不创建新任务
            if clicked_widget and hasattr(clicked_widget, 'text') and '•' in clicked_widget.text():
                return

            # 左键点击空白处 - 创建新任务
            self.show_task_editor_for_date(day_date)
        elif event.button() == Qt.MouseButton.RightButton:
            # 右键点击 - 显示该日期的任务列表
            self.show_date_tasks(day_date)

    def show_task_editor_for_date(self, task_date):
        """为指定日期显示任务编辑器"""
        # 创建一个默认任务数据，预填日期
        task_data = {
            'base_date': task_date
        }
        self.show_task_editor(task_data)

    def show_date_tasks(self, task_date):
        """显示指定日期的任务列表"""
        tasks = self.task_manager.get_tasks_for_date(task_date)

        if not tasks:
            return

        # 创建任务列表对话框 - 使用淡粉色主题
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{task_date} 的任务")
        dialog.setFixedSize(450, 350)
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgba(255, 240, 245, 0.95);
                border: 1px solid rgba(219, 112, 147, 0.3);
                border-radius: 8px;
            }
            QPushButton {
                background-color: rgba(255, 182, 193, 0.7);
                color: #555555;
                border: 1px solid rgba(219, 112, 147, 0.4);
                padding: 5px 10px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgba(255, 182, 193, 0.9);
            }
        """)

        layout = QVBoxLayout(dialog)

        # 任务列表
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("background-color: transparent; border: none;")

        task_container = QWidget()
        task_container.setStyleSheet("background-color: transparent;")
        task_layout = QVBoxLayout(task_container)
        task_layout.setSpacing(5)

        for task in tasks:
            task_frame = QFrame()
            task_frame.setFrameStyle(QFrame.Shape.StyledPanel)
            task_frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: none;
                    border-radius: 4px;
                    padding: 5px;
                }
                QFrame:hover {
                    background-color: rgba(255, 255, 255, 0.9);
                }
            """)
            task_layout.addWidget(task_frame)

            task_frame_layout = QHBoxLayout(task_frame)

            # 任务状态和标题
            status_layout = QVBoxLayout()

            # 任务标题
            title_label = QLabel(task['title'])
            title_label.setFont(QFont("Microsoft YaHei", 9))
            if task.get('completed', False):
                title_label.setStyleSheet(
                    "color: #999999; text-decoration: line-through; background-color: transparent;")
            else:
                # 使用任务的自定义颜色
                text_color = task.get('color', '#333333')
                title_label.setStyleSheet(f"color: {text_color}; background-color: transparent; font-weight: bold;")

            status_layout.addWidget(title_label)

            # 任务时间
            if task.get('due_time'):
                time_label = QLabel(f"时间: {task['due_time']}")
                time_label.setFont(QFont("Microsoft YaHei", 8))
                time_label.setStyleSheet("color: #666666; background-color: transparent;")
                status_layout.addWidget(time_label)

            task_frame_layout.addLayout(status_layout, 1)

            # 按钮布局
            button_layout = QHBoxLayout()

            # 完成/取消完成按钮
            if task.get('completed', False):
                complete_btn = QPushButton("取消完成")
                complete_btn.setFixedSize(70, 25)
                complete_btn.clicked.connect(lambda checked, t=task, tf=task_frame, tl=title_label: self.handle_task_uncomplete(t, dialog, task_date, tf, tl))
            else:
                complete_btn = QPushButton("完成")
                complete_btn.setFixedSize(50, 25)
                complete_btn.clicked.connect(lambda checked, t=task, tf=task_frame, tl=title_label: self.handle_task_complete(t, dialog, task_date, tf, tl))

            button_layout.addWidget(complete_btn)

            # 编辑按钮
            edit_btn = QPushButton("编辑")
            edit_btn.setFixedSize(50, 25)
            edit_btn.clicked.connect(lambda checked, t=task: self.edit_task_from_dialog(t, dialog))
            button_layout.addWidget(edit_btn)

            # 删除按钮
            delete_btn = QPushButton("删除")
            delete_btn.setFixedSize(50, 25)
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 107, 107, 0.7);
                    color: white;
                }
                QPushButton:hover {
                    background-color: rgba(255, 107, 107, 0.9);
                }
            """)
            delete_btn.clicked.connect(lambda checked, t=task, d=dialog, td=task_date: self.handle_task_delete(t, d, td))
            button_layout.addWidget(delete_btn)

            task_frame_layout.addLayout(button_layout)

        task_layout.addStretch()
        scroll_area.setWidget(task_container)
        layout.addWidget(scroll_area)

        # 按钮区域
        button_layout = QHBoxLayout()

        # 新建任务按钮
        new_task_btn = QPushButton("新建任务")
        new_task_btn.clicked.connect(lambda: self.create_task_from_dialog(task_date, dialog))
        button_layout.addWidget(new_task_btn)

        button_layout.addStretch()

        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.accept)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def edit_task(self, task_data):
        """编辑指定任务"""
        # 确保 task_data 包含 id 字段
        if 'id' not in task_data:
            print("错误：尝试编辑的任务没有 ID")
            return

        # 关闭可能打开的任务列表对话框
        for dialog in self.findChildren(QDialog):
            if dialog.windowTitle().startswith("任务列表"):
                dialog.close()

        # 打开任务编辑器
        self.show_task_editor(task_data)

    def get_last_day_of_month(self, year, month):
        """获取月份的最后一天"""
        if month == 12:
            return date(year, 12, 31)
        else:
            return date(year, month + 1, 1) - timedelta(days=1)

    def on_task_clicked(self, task_data, event, display_date):
        """任务标签点击事件 - 编辑任务"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 左键点击任务标签 - 编辑该任务
            self.edit_task(task_data)
        elif event.button() == Qt.MouseButton.RightButton:
            # 右键点击任务标签 - 快速完成/取消完成任务
            if task_data.get('completed', False):
                # 如果任务已完成，右键点击取消完成
                self.uncomplete_task(task_data, display_date)
            else:
                # 如果任务未完成，右键点击快速完成
                self.quick_complete_task(task_data, display_date)

    def quick_complete_task(self, task_data, display_date):
        """快速完成任务"""
        try:
            # 标记任务为完成，使用当前显示的日期
            self.task_manager.complete_task_on_date(task_data['id'], display_date)

            # 刷新显示
            QTimer.singleShot(50, self.load_tasks)

            # 显示完成提示
            # self.show_info_message("任务完成", f"任务 '{task_data['title']}' 已完成")

        except Exception as e:
            print(f"快速完成任务时发生错误: {e}")
            self.show_error_message("错误", f"完成任务失败: {e}")
    
    def handle_task_complete(self, task_data, dialog, task_date, task_frame=None, title_label=None):
        """处理对话框中的任务完成操作"""
        try:
            # 标记任务为完成
            self.quick_complete_task(task_data, task_date)
            
            # 刷新对话框内容
            self.refresh_dialog_content(dialog, task_date)
            
        except Exception as e:
            print(f"处理任务完成时发生错误: {e}")
            self.show_error_message("错误", f"完成任务失败: {e}")
    
    def handle_task_uncomplete(self, task_data, dialog, task_date, task_frame=None, title_label=None):
        """处理对话框中的任务取消完成操作"""
        try:
            # 取消任务完成
            self.uncomplete_task(task_data, task_date)
            
            # 刷新对话框内容
            self.refresh_dialog_content(dialog, task_date)
            
        except Exception as e:
            print(f"处理任务取消完成时发生错误: {e}")
            self.show_error_message("错误", f"取消完成任务失败: {e}")
    
    def handle_task_delete(self, task_data, dialog, task_date):
        """处理对话框中的任务删除操作"""
        # 检查是否是重复任务
        is_repeat_task = task_data.get('repeat_mode') != 'none'
        
        if is_repeat_task:
            # 创建自定义消息框
            msg_box = QMessageBox()
            msg_box.setWindowTitle("确认删除")
            msg_box.setText(f"确定要删除任务 '{task_data['title']}' 吗？")
            
            # 添加自定义按钮
            delete_today_btn = msg_box.addButton("删当天", QMessageBox.ButtonRole.AcceptRole)
            delete_all_btn = msg_box.addButton("全删", QMessageBox.ButtonRole.DestructiveRole)
            cancel_btn = msg_box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
            
            msg_box.setDefaultButton(cancel_btn)
            msg_box.exec()
            
            clicked_btn = msg_box.clickedButton()
            if clicked_btn == delete_today_btn:
                # 只删除当天的任务 - 使用跳过功能
                self.db.skip_task_on_date(task_data['id'], task_date)
                action = "只删除当天的任务"
            elif clicked_btn == delete_all_btn:
                # 删除所有日期的重复任务
                self.db.delete_task(task_data['id'])
                action = "删除所有日期的重复任务"
            else:
                # 取消删除
                return
        else:
            # 非重复任务，直接删除
            reply = QMessageBox.question(
                self,
                "确认删除",
                f"确定要删除任务 '{task_data['title']}' 吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            self.db.delete_task(task_data['id'])
            action = "删除任务"
        
        try:
            # 刷新显示
            QTimer.singleShot(50, self.load_tasks)
            
            # 刷新对话框内容
            self.refresh_dialog_content(dialog, task_date)
            
        except Exception as e:
            print(f"处理任务删除时发生错误: {e}")
            self.show_error_message("错误", f"操作失败: {e}")
    
    def refresh_dialog_content(self, dialog, task_date):
        """刷新对话框内容"""
        # 关闭当前对话框
        dialog.close()
        
        # 重新显示对话框
        QTimer.singleShot(10, lambda: self.show_date_tasks(task_date))

    def show_info_message(self, title, message):
        """显示信息消息"""
        try:
            QMessageBox.information(self, title, message)
        except Exception as e:
            print(f"显示信息消息时发生错误: {e}")

    def edit_task_from_dialog(self, task_data, dialog):
        """从对话框编辑任务"""
        dialog.close()
        self.edit_task(task_data)

    def delete_task_from_dialog(self, task_data, dialog):
        """从对话框删除任务"""
        # 检查是否是重复任务
        is_repeat_task = task_data.get('repeat_mode') != 'none'
        
        if is_repeat_task:
            # 创建自定义消息框
            msg_box = QMessageBox()
            msg_box.setWindowTitle("确认删除")
            msg_box.setText(f"确定要删除任务 '{task_data['title']}' 吗？")
            
            # 添加自定义按钮
            delete_today_btn = msg_box.addButton("删当天", QMessageBox.ButtonRole.AcceptRole)
            delete_all_btn = msg_box.addButton("全删", QMessageBox.ButtonRole.DestructiveRole)
            cancel_btn = msg_box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
            
            msg_box.setDefaultButton(cancel_btn)
            msg_box.exec()
            
            clicked_btn = msg_box.clickedButton()
            if clicked_btn == delete_today_btn:
                # 只删除当天的任务 - 使用跳过功能
                task_date = date.today()  # 假设当前日期
                self.db.skip_task_on_date(task_data['id'], task_date)
                action = "只删除当天的任务"
            elif clicked_btn == delete_all_btn:
                # 删除所有日期的重复任务
                self.db.delete_task(task_data['id'])
                action = "删除所有日期的重复任务"
            else:
                # 取消删除
                return
        else:
            # 非重复任务，直接删除
            reply = QMessageBox.question(
                self,
                "确认删除",
                f"确定要删除任务 '{task_data['title']}' 吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            self.db.delete_task(task_data['id'])
            action = "删除任务"
        
        try:
            dialog.close()
            # 刷新显示
            QTimer.singleShot(50, self.load_tasks)
            self.show_info_message("操作成功", f"任务 '{task_data['title']}' {action} 成功")
        except Exception as e:
            self.show_error_message("操作失败", f"{action}时发生错误: {e}")

    def create_task_from_dialog(self, task_date, dialog):
        """从对话框创建新任务"""
        dialog.close()
        self.show_task_editor_for_date(task_date)

    def uncomplete_task(self, task_data, display_date):
        """取消完成任务"""
        try:
            # 调用任务管理器取消任务完成状态，使用当前显示的日期
            success = self.task_manager.uncomplete_task_on_date(task_data['id'], display_date)
            
            if success:
                # 刷新显示
                QTimer.singleShot(50, self.load_tasks)
                # self.show_info_message("任务恢复", f"任务 '{task_data['title']}' 已恢复为未完成")
            else:
                self.show_info_message("提示", f"任务 '{task_data['title']}' 未找到完成记录")
        except Exception as e:
            print(f"取消完成任务时发生错误: {e}")
            self.show_error_message("错误", f"取消完成任务失败: {e}")
    
    def transfer_yesterday_tasks(self):
        """将前一天未完成的任务转到今天"""
        try:
            # 获取昨天和今天的日期
            today = date.today()
            yesterday = today - timedelta(days=1)
            
            # 获取昨天的所有任务
            yesterday_tasks = self.task_manager.get_tasks_for_date(yesterday)
            
            # 筛选出未完成的任务
            incomplete_tasks = [task for task in yesterday_tasks if not task.get('completed', False)]
            
            if not incomplete_tasks:
                QMessageBox.information(self, "任务流转", "昨天没有未完成的任务")
                return
            
            # 将未完成的任务转到今天
            transferred_count = 0
            for task in incomplete_tasks:
                # 跳过重复任务，因为它们会自动在今天显示
                if task.get('repeat_mode') == 'none':
                    # 创建新的任务，将base_date改为今天
                    new_task_data = task.copy()
                    new_task_data.pop('id', None)  # 移除id，创建新任务
                    new_task_data.pop('completed', None)  # 移除completed状态
                    new_task_data['base_date'] = today
                    
                    # 添加新任务
                    task_id = self.db.add_task(new_task_data)
                    if task_id is not None:
                        transferred_count += 1
            
            # 刷新显示
            QTimer.singleShot(50, self.load_tasks)
            
            # 显示流转结果
            # QMessageBox.information(self, "任务流转", f"成功将 {transferred_count} 个昨天未完成的任务转到今天")
            
        except Exception as e:
            print(f"任务流转时发生错误: {e}")
            self.show_error_message("错误", f"任务流转失败: {e}")