from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QComboBox, QDateEdit, QTimeEdit, QGroupBox, QRadioButton,
    QButtonGroup, QSpinBox, QCheckBox, QTabWidget, QWidget, QGridLayout
)
from PyQt6.QtCore import Qt, QTime, QDate
from PyQt6.QtGui import QFont
from datetime import datetime, date


class TaskEditor(QDialog):
    """任务编辑器对话框"""

    def __init__(self, task_data=None, parent=None):
        super().__init__(parent)
        self.task_data = task_data or {}
        # 根据是否有 id 设置窗口标题
        if task_data and 'id' in task_data:
            self.setWindowTitle("编辑任务")
        else:
            self.setWindowTitle("新建任务")

        self.setFixedSize(500, 600)
        self.init_ui()

        # 如果提供了基础日期，设置日期编辑器
        if task_data and 'base_date' in task_data:
            base_date = task_data['base_date']
            if isinstance(base_date, date):
                self.date_edit.setDate(QDate(base_date.year, base_date.month, base_date.day))

        if task_data:
            self.load_task_data()

    def init_ui(self):
        layout = QVBoxLayout(self)

        self.setStyleSheet("""
                QDialog {
                    background-color: rgba(255, 240, 245, 0.95);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    border-radius: 8px;
                }
                QLineEdit, QTextEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox {
                    background-color: rgba(255, 255, 255, 0.8);
                    border: 1px solid rgba(219, 112, 147, 0.4);
                    border-radius: 4px;
                    padding: 5px;
                }
                QPushButton {
                    background-color: rgba(255, 182, 193, 0.7);
                    color: #555555;
                    border: 1px solid rgba(219, 112, 147, 0.4);
                    padding: 8px 16px;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 182, 193, 0.9);
                }
                QTabWidget::pane {
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    background-color: rgba(255, 255, 255, 0.8);
                    border-radius: 4px;
                }
                QTabBar::tab {
                    background-color: rgba(255, 228, 225, 0.7);
                    border: 1px solid rgba(219, 112, 147, 0.3);
                    padding: 8px 16px;
                    border-top-left-radius: 4px;
                    border-top-right-radius: 4px;
                }
                QTabBar::tab:selected {
                    background-color: rgba(255, 182, 193, 0.7);
                }
                QRadioButton {
                    background-color: transparent;
                    color: #555555;
                    font-size: 12px;
                    margin: 5px 0;
                    padding-left: 5px;
                }
                QRadioButton::indicator {
                    width: 12px;
                    height: 10px;
                    border: 2px solid #BBBBBB;
                    border-radius: 8px;
                    background-color: white;
                }
                QRadioButton::indicator:checked {
                    background-color: #4A90E2;
                    border: 2px solid #4A90E2;
                }
                QLabel {
                    background-color: transparent;
                }
            """)

        # 选项卡
        self.tabs = QTabWidget()

        # 基本设置选项卡
        basic_tab = QWidget()
        self.setup_basic_tab(basic_tab)
        self.tabs.addTab(basic_tab, "基本设置")

        # 重复规则选项卡
        repeat_tab = QWidget()
        self.setup_repeat_tab(repeat_tab)
        self.tabs.addTab(repeat_tab, "重复规则")

        # 详细信息选项卡
        details_tab = QWidget()
        self.setup_details_tab(details_tab)
        self.tabs.addTab(details_tab, "详细信息")

        layout.addWidget(self.tabs)

        # 按钮区域
        button_layout = QHBoxLayout()

        self.save_btn = QPushButton("保存")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4A90E2;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #357ABD;
            }
        """)
        self.save_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(self.save_btn)

        layout.addLayout(button_layout)

    def setup_basic_tab(self, tab):
        layout = QVBoxLayout(tab)

        # 任务标题
        layout.addWidget(QLabel("任务标题 *"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("输入任务标题...")
        layout.addWidget(self.title_edit)

        # 字体颜色选择
        layout.addWidget(QLabel("字体颜色"))
        self.text_color_combo = QComboBox()
        self.text_color_combo.addItems(["黑色", "红色", "蓝色", "绿色", "紫色", "橙色"])
        self.text_color_combo.setCurrentText("黑色")
        layout.addWidget(self.text_color_combo)

        # 任务描述
        layout.addWidget(QLabel("任务描述"))
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        self.desc_edit.setPlaceholderText("输入任务描述...")
        layout.addWidget(self.desc_edit)

        # 日期时间
        time_layout = QHBoxLayout()

        date_layout = QVBoxLayout()
        date_layout.addWidget(QLabel("日期"))
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        date_layout.addWidget(self.date_edit)

        time_layout.addLayout(date_layout)

        time_input_layout = QVBoxLayout()
        time_input_layout.addWidget(QLabel("时间 (可选)"))
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setDisplayFormat("HH:mm")
        time_input_layout.addWidget(self.time_edit)

        time_layout.addLayout(time_input_layout)

        layout.addLayout(time_layout)

        # 任务颜色选择
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("任务颜色:"))

        self.color_combo = QComboBox()
        self.color_combo.addItems(["蓝色", "红色", "绿色", "紫色", "橙色", "棕色"])
        self.color_combo.setCurrentText("蓝色")
        color_layout.addWidget(self.color_combo)

        # 颜色预览
        self.color_preview = QLabel()
        self.color_preview.setFixedSize(20, 20)
        self.color_preview.setStyleSheet("background-color: #4A90E2; border-radius: 3px;")
        color_layout.addWidget(self.color_preview)

        color_layout.addStretch()
        layout.addLayout(color_layout)

        # 连接颜色选择事件
        self.color_combo.currentTextChanged.connect(self.update_color_preview)

        # 分类
        layout.addWidget(QLabel("分类"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(["工作", "学习", "生活", "健康", "其他"])
        layout.addWidget(self.category_combo)

        layout.addStretch()

    def update_color_preview(self, color_name):
        """更新颜色预览"""
        color_mapping = {
            "蓝色": "#4A90E2",
            "红色": "#E74C3C",
            "绿色": "#27AE60",
            "紫色": "#9B59B6",
            "橙色": "#E67E22",
            "棕色": "#A0522D"
        }

        color_hex = color_mapping.get(color_name, "#4A90E2")
        self.color_preview.setStyleSheet(f"background-color: {color_hex}; border-radius: 3px;")

    def setup_repeat_tab(self, tab):
        layout = QVBoxLayout(tab)

        # 重复模式选择
        self.repeat_group = QButtonGroup()

        no_repeat_rb = QRadioButton("不重复")
        no_repeat_rb.setChecked(True)
        self.repeat_group.addButton(no_repeat_rb, 0)
        layout.addWidget(no_repeat_rb)

        daily_rb = QRadioButton("每日重复")
        self.repeat_group.addButton(daily_rb, 1)
        layout.addWidget(daily_rb)

        daily_workday_rb = QRadioButton("每个工作日重复")
        self.repeat_group.addButton(daily_workday_rb, 2)
        layout.addWidget(daily_workday_rb)

        weekly_rb = QRadioButton("每周重复")
        self.repeat_group.addButton(weekly_rb, 3)
        layout.addWidget(weekly_rb)

        monthly_fixed_rb = QRadioButton("每月固定日期重复")
        self.repeat_group.addButton(monthly_fixed_rb, 4)
        layout.addWidget(monthly_fixed_rb)

        monthly_workdays_rb = QRadioButton("每月前N个工作日")
        self.repeat_group.addButton(monthly_workdays_rb, 5)
        layout.addWidget(monthly_workdays_rb)

        monthly_tenday_rb = QRadioButton("每旬重复 (1, 11, 21号)")
        self.repeat_group.addButton(monthly_tenday_rb, 6)
        layout.addWidget(monthly_tenday_rb)

        quarterly_rb = QRadioButton("季度重复")
        self.repeat_group.addButton(quarterly_rb, 7)
        layout.addWidget(quarterly_rb)

        yearly_rb = QRadioButton("年度重复")
        self.repeat_group.addButton(yearly_rb, 8)
        layout.addWidget(yearly_rb)

        # 重复规则配置区域
        self.repeat_config_widget = QWidget()
        self.repeat_config_layout = QVBoxLayout(self.repeat_config_widget)
        layout.addWidget(self.repeat_config_widget)

        # 完成规则
        layout.addWidget(QLabel("完成规则"))
        self.completion_rule_combo = QComboBox()
        self.completion_rule_combo.addItem("每次都出现", "show_all")
        self.completion_rule_combo.addItem("完成后跳过后续出现", "skip_remaining")
        layout.addWidget(self.completion_rule_combo)

        layout.addStretch()

        # 连接信号
        self.repeat_group.buttonClicked.connect(self.on_repeat_mode_changed)
        # 初始化配置界面
        self.on_repeat_mode_changed(no_repeat_rb)

    def setup_details_tab(self, tab):
        layout = QVBoxLayout(tab)

        # 联系人信息
        layout.addWidget(QLabel("联系人信息"))

        contact_layout = QHBoxLayout()
        contact_layout.addWidget(QLabel("姓名"))
        self.contact_name_edit = QLineEdit()
        contact_layout.addWidget(self.contact_name_edit)

        contact_layout.addWidget(QLabel("电话"))
        self.contact_phone_edit = QLineEdit()
        contact_layout.addWidget(self.contact_phone_edit)

        layout.addLayout(contact_layout)

        # 参考链接
        layout.addWidget(QLabel("参考链接"))
        self.reference_url_edit = QLineEdit()
        self.reference_url_edit.setPlaceholderText("https://...")
        layout.addWidget(self.reference_url_edit)

        layout.addStretch()

    def on_repeat_mode_changed(self, button):
        """重复模式改变事件"""
        # 清空配置区域
        for i in reversed(range(self.repeat_config_layout.count())):
            widget = self.repeat_config_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        mode_id = self.repeat_group.id(button)

        if mode_id == 3:  # 每周重复
            weekdays_label = QLabel("选择星期:")
            self.repeat_config_layout.addWidget(weekdays_label)

            # 星期选择器
            weekdays_layout = QHBoxLayout()
            weekdays_layout.setSpacing(10)
            
            self.weekday_checkboxes = []
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            
            for i, weekday in enumerate(weekdays):
                checkbox = QCheckBox(weekday)
                checkbox.setStyleSheet("background-color: transparent;")
                self.weekday_checkboxes.append(checkbox)
                weekdays_layout.addWidget(checkbox)
            
            self.repeat_config_layout.addLayout(weekdays_layout)
            
            # 设置默认值
            if hasattr(self, 'task_data') and self.task_data:
                repeat_config = self.task_data.get('repeat_config', {})
                selected_weekdays = repeat_config.get('weekdays', [0])
                for i, checkbox in enumerate(self.weekday_checkboxes):
                    if i in selected_weekdays:
                        checkbox.setChecked(True)
            else:
                # 默认选中当前星期
                current_weekday = self.date_edit.date().dayOfWeek() - 1  # 转换为0-6范围
                self.weekday_checkboxes[current_weekday].setChecked(True)

        elif mode_id == 4:  # 每月固定日期
            days_label = QLabel("选择日期 (多选用逗号分隔):")
            self.repeat_config_layout.addWidget(days_label)

            days_edit = QLineEdit()
            days_edit.setPlaceholderText("例如: 1,15,28")
            self.days_edit = days_edit  # 保存引用
            self.repeat_config_layout.addWidget(days_edit)

        elif mode_id == 5:  # 每月前N个工作日
            count_label = QLabel("前N个工作日:")
            self.repeat_config_layout.addWidget(count_label)

            count_spin = QSpinBox()
            count_spin.setRange(1, 31)
            count_spin.setValue(5)
            self.count_spin = count_spin  # 保存引用
            self.repeat_config_layout.addWidget(count_spin)

        elif mode_id == 7:  # 季度重复
            rule_combo = QComboBox()
            rule_combo.addItem("季度第一个月最后一天", "first_month_last_day")
            rule_combo.addItem("季度第二个月第一天", "second_month_first_day")
            rule_combo.addItem("季度初N个工作日", "first_workdays")
            self.rule_combo = rule_combo  # 保存引用
            self.repeat_config_layout.addWidget(rule_combo)

            # 添加工作日数量配置
            workday_count_label = QLabel("工作日数量:")
            self.repeat_config_layout.addWidget(workday_count_label)

            workday_count_spin = QSpinBox()
            workday_count_spin.setRange(1, 30)
            workday_count_spin.setValue(5)
            self.workday_count_spin = workday_count_spin
            self.repeat_config_layout.addWidget(workday_count_spin)

        else:
            # 其他模式显示提示
            tip_label = QLabel("当前模式无需额外配置")
            tip_label.setStyleSheet("color: #666; font-style: italic;")
            self.repeat_config_layout.addWidget(tip_label)

            # 可以根据选择显示更多配置...

    def load_task_data(self):
        """加载任务数据到表单"""
        if not self.task_data:
            return

        # 安全地设置任务标题
        self.title_edit.setText(self.task_data.get('title', ''))
        self.desc_edit.setPlainText(self.task_data.get('description', ''))

        # 设置日期时间
        if 'base_date' in self.task_data:
            base_date_str = self.task_data['base_date']
            if isinstance(base_date_str, str):
                base_date = QDate.fromString(base_date_str, Qt.DateFormat.ISODate)
            else:
                # 如果已经是date对象
                base_date = QDate(base_date_str.year, base_date_str.month, base_date_str.day)
            self.date_edit.setDate(base_date)

        if self.task_data.get('due_time'):
            time_parts = self.task_data['due_time'].split(':')
            if len(time_parts) == 2:
                time = QTime(int(time_parts[0]), int(time_parts[1]))
                self.time_edit.setTime(time)

        # 设置任务颜色
        color_hex = self.task_data.get('color', '#4A90E2')
        color_mapping = {
            "#4A90E2": "蓝色",
            "#E74C3C": "红色",
            "#27AE60": "绿色",
            "#9B59B6": "紫色",
            "#E67E22": "橙色",
            "#A0522D": "棕色"
        }
        color_name = color_mapping.get(color_hex, "蓝色")
        index = self.color_combo.findText(color_name)
        if index >= 0:
            self.color_combo.setCurrentIndex(index)

        # 设置分类
        category = self.task_data.get('category', '工作')
        index = self.category_combo.findText(category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)

        # 设置重复模式
        repeat_mode = self.task_data.get('repeat_mode', 'none')
        mode_mapping = {
            'none': 0, 'daily': 1, 'daily_workday': 2, 'weekly': 3,
            'monthly_fixed': 4, 'monthly_workdays': 5, 'monthly_tenday': 6,
            'quarterly': 7, 'yearly_workdays': 8
        }

        if repeat_mode in mode_mapping:
            button_id = mode_mapping[repeat_mode]
            button = self.repeat_group.button(button_id)
            if button:
                button.setChecked(True)
                # 触发配置界面更新
                self.on_repeat_mode_changed(button)

        # 设置完成规则
        completion_rule = self.task_data.get('completion_rule', 'show_all')
        index = self.completion_rule_combo.findData(completion_rule)
        if index >= 0:
            self.completion_rule_combo.setCurrentIndex(index)

        # 设置详细信息
        self.contact_name_edit.setText(self.task_data.get('contact_name', ''))
        self.contact_phone_edit.setText(self.task_data.get('contact_phone', ''))
        self.reference_url_edit.setText(self.task_data.get('reference_url', ''))

    def get_task_data(self):
        """从表单获取任务数据"""
        task_data = {
            'title': self.title_edit.text().strip(),
            'description': self.desc_edit.toPlainText().strip(),
            'base_date': self.date_edit.date().toPyDate(),  # 返回Python date对象
            'category': self.category_combo.currentText(),
            'completion_rule': self.completion_rule_combo.currentData()
        }

        # 验证必填字段
        if not task_data['title']:
            # 可以在这里添加错误提示
            return None

        # 时间
        if self.time_edit.time() != QTime(0, 0):
            task_data['due_time'] = self.time_edit.time().toString("HH:mm")

        # 任务颜色
        color_mapping = {
            "蓝色": "#4A90E2",
            "红色": "#E74C3C",
            "绿色": "#27AE60",
            "紫色": "#9B59B6",
            "橙色": "#E67E22",
            "棕色": "#A0522D"
        }
        color_name = self.color_combo.currentText()
        task_data['color'] = color_mapping.get(color_name, "#4A90E2")

        # 重复模式
        button_id = self.repeat_group.checkedId()
        mode_mapping = {
            0: 'none', 1: 'daily', 2: 'daily_workday', 3: 'weekly',
            4: 'monthly_fixed', 5: 'monthly_workdays', 6: 'monthly_tenday',
            7: 'quarterly', 8: 'yearly_workdays'
        }

        task_data['repeat_mode'] = mode_mapping.get(button_id, 'none')

        # 重复配置
        repeat_config = {}
        if button_id == 3:  # 每周重复
            if hasattr(self, 'weekday_checkboxes'):
                selected_weekdays = []
                for i, checkbox in enumerate(self.weekday_checkboxes):
                    if checkbox.isChecked():
                        selected_weekdays.append(i)
                repeat_config['weekdays'] = selected_weekdays
                
        elif button_id == 4:  # 每月固定日期
            if hasattr(self, 'days_edit'):
                days_text = self.days_edit.text().strip()
                if days_text:
                    try:
                        days = [int(day.strip()) for day in days_text.split(',')]
                        repeat_config['days'] = days
                    except ValueError:
                        # 日期格式错误，使用默认
                        repeat_config['days'] = [self.date_edit.date().day()]

        elif button_id == 5:  # 每月前N个工作日
            if hasattr(self, 'count_spin'):
                repeat_config['count'] = self.count_spin.value()

        elif button_id == 7:  # 季度重复
            if hasattr(self, 'rule_combo'):
                repeat_config['type'] = self.rule_combo.currentData()
                if hasattr(self, 'workday_count_spin'):
                    repeat_config['count'] = self.workday_count_spin.value()

        task_data['repeat_config'] = repeat_config

        # 联系人信息
        if self.contact_name_edit.text() or self.contact_phone_edit.text():
            task_data['contact_name'] = self.contact_name_edit.text()
            task_data['contact_phone'] = self.contact_phone_edit.text()

        if self.reference_url_edit.text():
            task_data['reference_url'] = self.reference_url_edit.text()

        return task_data