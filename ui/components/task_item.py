from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTextEdit, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QPalette, QColor
from datetime import datetime


class TaskItem(QFrame):
    """任务项组件"""
    taskCompleted = pyqtSignal(int, str)  # task_id, completion_date
    taskDeleted = pyqtSignal(int)

    def __init__(self, task_data, parent=None):
        super().__init__(parent)
        self.task_data = task_data
        self.is_expanded = False

        # 确保所有属性都有初始值
        self.complete_btn = None
        self.title_label = None
        self.time_label = None
        self.expand_btn = None
        self.details_widget = None
        self.details_layout = None

        self.init_ui()

    def init_ui(self):
        try:
            self.setFrameStyle(QFrame.Shape.StyledPanel)
            self.setLineWidth(1)
            self.setMaximumHeight(300)
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

            layout = QVBoxLayout(self)
            layout.setContentsMargins(12, 8, 12, 8)
            layout.setSpacing(6)

            # 顶部行
            top_layout = QHBoxLayout()

            # 完成按钮
            self.complete_btn = QPushButton()
            self.complete_btn.setFixedSize(20, 20)
            self.complete_btn.setCheckable(True)
            self.complete_btn.setChecked(self.task_data.get('completed', False))
            self.complete_btn.clicked.connect(self.on_complete_clicked)

            # 任务标题
            self.title_label = QLabel(self.task_data.get('title', '无标题'))
            self.title_label.setFont(QFont("Microsoft YaHei", 10))
            self.title_label.setWordWrap(True)

            # 时间标签
            time_text = ""
            if self.task_data.get('due_time'):
                time_text = self.task_data['due_time']

            self.time_label = QLabel(time_text)
            self.time_label.setFont(QFont("Microsoft YaHei", 9))
            self.time_label.setStyleSheet("color: #666;")

            # 展开按钮
            self.expand_btn = QPushButton("▶")
            self.expand_btn.setFixedSize(20, 20)
            self.expand_btn.setStyleSheet("border: none; color: #666;")
            self.expand_btn.clicked.connect(self.toggle_expand)

            top_layout.addWidget(self.complete_btn)
            top_layout.addWidget(self.title_label, 1)
            top_layout.addWidget(self.time_label)
            top_layout.addWidget(self.expand_btn)

            layout.addLayout(top_layout)

            # 详情区域（初始隐藏）
            self.details_widget = QWidget()
            self.details_layout = QVBoxLayout(self.details_widget)
            self.details_layout.setContentsMargins(30, 0, 0, 0)

            # 添加详情内容
            self.setup_details_content()

            self.details_widget.setVisible(False)
            layout.addWidget(self.details_widget)

            # 更新样式
            self.update_complete_button()
            self.update_style()

        except Exception as e:
            print(f"初始化任务项UI时出错: {e}")
            # 创建最小化的错误恢复UI
            self.setup_minimal_ui()

    def setup_minimal_ui(self):
        """设置最小化UI（错误恢复）"""
        try:
            # 清空现有布局
            if self.layout():
                while self.layout().count():
                    item = self.layout().takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()

            layout = QVBoxLayout(self)
            layout.setContentsMargins(8, 8, 8, 8)

            # 只显示标题
            title_text = self.task_data.get('title', '未知任务')
            error_label = QLabel(f"⚠️ {title_text}")
            error_label.setWordWrap(True)
            layout.addWidget(error_label)

        except Exception as e:
            print(f"设置最小化UI时出错: {e}")

    def setup_details_content(self):
        """设置详情内容"""
        try:
            # 描述
            if self.task_data.get('description'):
                desc_label = QLabel(self.task_data['description'])
                desc_label.setWordWrap(True)
                desc_label.setStyleSheet("color: #666; margin-bottom: 8px;")
                self.details_layout.addWidget(desc_label)

            # 联系人信息
            if self.task_data.get('contact_name') or self.task_data.get('contact_phone'):
                contact_text = ""
                if self.task_data.get('contact_name'):
                    contact_text += self.task_data['contact_name']
                if self.task_data.get('contact_phone'):
                    contact_text += f" - {self.task_data['contact_phone']}"

                contact_label = QLabel(f"📞 {contact_text}")
                contact_label.setStyleSheet("color: #666; margin-bottom: 4px;")
                self.details_layout.addWidget(contact_label)

            # 参考链接
            if self.task_data.get('reference_url'):
                url_label = QLabel(f"🔗 {self.task_data['reference_url']}")
                url_label.setStyleSheet("color: #4A90E2; margin-bottom: 8px;")
                url_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                self.details_layout.addWidget(url_label)

            # 删除按钮
            delete_btn = QPushButton("删除")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ff4757;
                    color: white;
                    border: none;
                    padding: 4px 8px;
                    border-radius: 4px;
                    font-size: 9px;
                }
                QPushButton:hover {
                    background-color: #ff3742;
                }
            """)
            delete_btn.clicked.connect(self.on_delete_clicked)
            self.details_layout.addWidget(delete_btn)

        except Exception as e:
            print(f"设置详情内容时出错: {e}")

    def update_complete_button(self):
        """更新完成按钮样式"""
        try:
            if not self.complete_btn:
                return

            if self.complete_btn.isChecked():
                self.complete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #50C878;
                        border: 2px solid #50C878;
                        border-radius: 10px;
                    }
                    QPushButton:hover {
                        background-color: #45B369;
                        border-color: #45B369;
                    }
                """)
                if self.title_label:
                    self.title_label.setStyleSheet("color: #999; text-decoration: line-through;")
            else:
                self.complete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: white;
                        border: 2px solid #CCC;
                        border-radius: 10px;
                    }
                    QPushButton:hover {
                        border-color: #50C878;
                    }
                """)
                if self.title_label:
                    self.title_label.setStyleSheet("color: #333;")
        except Exception as e:
            print(f"更新完成按钮样式时出错: {e}")

    # 在 TaskItem 类的 update_style 方法中添加字体颜色支持
    def update_style(self):
        """更新整体样式"""
        try:
            if self.task_data.get('completed'):
                # 已完成任务 - 灰色划掉
                self.setStyleSheet("""
                    QFrame {
                        background-color: rgba(248, 249, 250, 0.7);
                        border: none;
                        border-radius: 6px;
                    }
                """)
                if self.title_label:
                    self.title_label.setStyleSheet("color: #999; text-decoration: line-through;")
            else:
                # 未完成任务 - 使用任务颜色或默认颜色
                color = self.task_data.get('color', '#4A90E2')
                self.setStyleSheet(f"""
                    QFrame {{
                        background-color: rgba(255, 255, 255, 0.8);
                        border: none;
                        border-radius: 6px;
                    }}
                """)
                if self.title_label:
                    # 使用任务颜色或默认颜色
                    text_color = self.task_data.get('text_color', '#333333')
                    self.title_label.setStyleSheet(f"color: {text_color};")
        except Exception as e:
            print(f"更新样式时出错: {e}")

    def on_complete_clicked(self):
        """完成按钮点击事件"""
        try:
            self.update_complete_button()
            self.update_style()

            completion_date = datetime.now().date().isoformat()
            self.taskCompleted.emit(self.task_data['id'], completion_date)
        except Exception as e:
            print(f"处理完成点击时出错: {e}")

    def on_delete_clicked(self):
        """删除按钮点击事件"""
        try:
            self.taskDeleted.emit(self.task_data['id'])
        except Exception as e:
            print(f"处理删除点击时出错: {e}")

    def toggle_expand(self):
        """切换展开状态"""
        try:
            self.is_expanded = not self.is_expanded

            if self.is_expanded:
                if self.expand_btn:
                    self.expand_btn.setText("▼")
                if self.details_widget:
                    self.details_widget.setVisible(True)
            else:
                if self.expand_btn:
                    self.expand_btn.setText("▶")
                if self.details_widget:
                    self.details_widget.setVisible(False)
        except Exception as e:
            print(f"切换展开状态时出错: {e}")