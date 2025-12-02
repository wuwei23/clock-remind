from PyQt6.QtWidgets import (
    QWidget, QGridLayout, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor
from datetime import date, timedelta


class CalendarWidget(QWidget):
    """日历组件"""
    dateSelected = pyqtSignal(date)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_date = date.today()
        self.selected_date = date.today()
        self.init_ui()
        self.update_calendar()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 头部 - 年月导航
        header_layout = QHBoxLayout()

        self.prev_month_btn = QPushButton("‹")
        self.prev_month_btn.setFixedSize(30, 30)
        self.prev_month_btn.clicked.connect(self.prev_month)

        self.month_label = QLabel()
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.month_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))

        self.next_month_btn = QPushButton("›")
        self.next_month_btn.setFixedSize(30, 30)
        self.next_month_btn.clicked.connect(self.next_month)

        header_layout.addWidget(self.prev_month_btn)
        header_layout.addWidget(self.month_label, 1)
        header_layout.addWidget(self.next_month_btn)

        layout.addLayout(header_layout)

        # 星期标题
        weekdays_layout = QGridLayout()
        weekdays = ["日", "一", "二", "三", "四", "五", "六"]

        for i, day in enumerate(weekdays):
            label = QLabel(day)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("font-weight: bold; color: #666;")
            weekdays_layout.addWidget(label, 0, i)

        layout.addLayout(weekdays_layout)

        # 日期网格
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(2)
        layout.addLayout(self.grid_layout)

        # 设置样式
        self.setStyleSheet("""
            QPushButton {
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #E3F2FD;
            }
        """)

    def update_calendar(self):
        """更新日历显示"""
        # 清空现有日期按钮
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # 更新月份标签
        self.month_label.setText(f"{self.current_date.year}年{self.current_date.month}月")

        # 计算月份的第一天和最后一天
        first_day = date(self.current_date.year, self.current_date.month, 1)
        last_day = self.get_last_day_of_month(self.current_date.year, self.current_date.month)

        # 计算第一天是星期几 (0=周日, 6=周六)
        first_weekday = first_day.weekday()

        # 填充日期
        current_day = first_day - timedelta(days=first_weekday)
        row, col = 1, 0

        for _ in range(42):  # 6周
            day_btn = QPushButton(str(current_day.day))
            day_btn.setFixedSize(32, 32)
            day_btn.setProperty("date", current_day)
            day_btn.clicked.connect(lambda checked, d=current_day: self.on_date_clicked(d))

            # 设置样式
            style_sheet = ""

            if current_day.month != self.current_date.month:
                # 非本月日期
                style_sheet = "color: #CCC;"
            elif current_day == date.today():
                # 今天
                style_sheet = "background-color: #4A90E2; color: white; font-weight: bold;"
            elif current_day == self.selected_date:
                # 选中日期
                style_sheet = "background-color: #E3F2FD; color: #4A90E2; font-weight: bold;"

            day_btn.setStyleSheet(style_sheet)

            self.grid_layout.addWidget(day_btn, row, col)

            col += 1
            if col > 6:
                col = 0
                row += 1

            current_day += timedelta(days=1)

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
        self.update_calendar()

    def next_month(self):
        """下个月"""
        if self.current_date.month == 12:
            self.current_date = date(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = date(self.current_date.year, self.current_date.month + 1, 1)
        self.update_calendar()

    def on_date_clicked(self, clicked_date):
        """日期点击事件"""
        self.selected_date = clicked_date
        self.dateSelected.emit(clicked_date)
        self.update_calendar()

    def set_selected_date(self, new_date):
        """设置选中日期"""
        self.selected_date = new_date
        if new_date.month != self.current_date.month:
            self.current_date = date(new_date.year, new_date.month, 1)
        self.update_calendar()