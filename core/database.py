import sqlite3
import json
from datetime import datetime, date
from pathlib import Path
import threading


class DatabaseManager:
    def __init__(self, db_path="smart_calendar.db"):
        self.db_path = db_path
        self._lock = threading.Lock()  # 添加线程锁
        self.init_database()

    def init_database(self):
        """初始化数据库表结构"""
        with self._lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()

                    # 启用外键支持
                    cursor.execute("PRAGMA foreign_keys = ON")

                    # 任务表
                    cursor.execute('''
                        CREATE TABLE IF NOT EXISTS tasks (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            title TEXT NOT NULL,
                            description TEXT,
                            base_date TEXT NOT NULL,
                            due_time TEXT,
                            repeat_mode TEXT NOT NULL DEFAULT 'none',
                            repeat_config TEXT,
                            completion_rule TEXT DEFAULT 'show_all',
                            category TEXT DEFAULT 'default',
                            color TEXT DEFAULT '#4A90E2',
                            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                            is_active INTEGER DEFAULT 1
                        )
                    ''')

                    # 任务完成记录表
                    cursor.execute('''
                        CREATE TABLE IF NOT EXISTS task_completions (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            task_id INTEGER,
                            completion_date TEXT NOT NULL,
                            notes TEXT,
                            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (task_id) REFERENCES tasks (id) ON DELETE CASCADE
                        )
                    ''')

                    # 任务跳过记录表（用于排除特定日期的重复任务）
                    cursor.execute('''
                        CREATE TABLE IF NOT EXISTS task_skips (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            task_id INTEGER,
                            skip_date TEXT NOT NULL,
                            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (task_id) REFERENCES tasks (id) ON DELETE CASCADE
                        )
                    ''')

                    # 任务详情表（扩展信息）
                    cursor.execute('''
                        CREATE TABLE IF NOT EXISTS task_details (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            task_id INTEGER,
                            contact_name TEXT,
                            contact_phone TEXT,
                            reference_url TEXT,
                            custom_data TEXT,
                            FOREIGN KEY (task_id) REFERENCES tasks (id) ON DELETE CASCADE
                        )
                    ''')

                    # 创建索引以提高查询性能
                    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tasks_base_date ON tasks(base_date)')
                    cursor.execute(
                        'CREATE INDEX IF NOT EXISTS idx_completions_task_date ON task_completions(task_id, completion_date)')
                    cursor.execute(
                        'CREATE INDEX IF NOT EXISTS idx_skips_task_date ON task_skips(task_id, skip_date)')

                    conn.commit()
                    print("数据库初始化成功")
            except Exception as e:
                print(f"数据库初始化失败: {e}")
                raise

    def add_task(self, task_data):
        """添加新任务 - 内存安全版本"""
        with self._lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    # 设置超时和隔离级别
                    conn.execute("PRAGMA busy_timeout = 3000")

                    cursor = conn.cursor()

                    # 处理重复配置
                    repeat_config = task_data.get('repeat_config', {})
                    repeat_config_json = json.dumps(repeat_config, ensure_ascii=False) if repeat_config else None

                    # 确保 base_date 是字符串格式
                    base_date = task_data['base_date']
                    if hasattr(base_date, 'isoformat'):
                        base_date = base_date.isoformat()

                    cursor.execute('''
                        INSERT INTO tasks 
                        (title, description, base_date, due_time, repeat_mode, repeat_config, completion_rule, category, color)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        task_data['title'],
                        task_data.get('description', ''),
                        base_date,
                        task_data.get('due_time', ''),
                        task_data.get('repeat_mode', 'none'),
                        repeat_config_json,
                        task_data.get('completion_rule', 'show_all'),
                        task_data.get('category', 'default'),
                        task_data.get('color', '#4A90E2')
                    ))

                    task_id = cursor.lastrowid

                    # 添加任务详情
                    contact_name = task_data.get('contact_name')
                    contact_phone = task_data.get('contact_phone')
                    reference_url = task_data.get('reference_url')

                    if contact_name or contact_phone or reference_url:
                        cursor.execute('''
                            INSERT INTO task_details 
                            (task_id, contact_name, contact_phone, reference_url, custom_data)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (
                            task_id,
                            contact_name,
                            contact_phone,
                            reference_url,
                            json.dumps(task_data.get('custom_data', {}), ensure_ascii=False)
                        ))

                    conn.commit()
                    print(f"任务添加成功，ID: {task_id}")
                    return task_id

            except sqlite3.Error as e:
                print(f"数据库错误 - 添加任务失败: {e}")
                return None
            except Exception as e:
                print(f"未知错误 - 添加任务失败: {e}")
                return None

    def update_task(self, task_id, task_data):
        """更新任务"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                repeat_config = task_data.get('repeat_config', {})
                repeat_config_json = json.dumps(repeat_config) if repeat_config else None

                # 确保 base_date 是字符串格式
                base_date = task_data['base_date']
                if hasattr(base_date, 'isoformat'):
                    base_date = base_date.isoformat()

                cursor.execute('''
                    UPDATE tasks SET
                    title=?, description=?, base_date=?, due_time=?, repeat_mode=?, 
                    repeat_config=?, completion_rule=?, category=?, color=?
                    WHERE id=?
                ''', (
                    task_data['title'],
                    task_data.get('description', ''),
                    base_date,
                    task_data.get('due_time', ''),
                    task_data.get('repeat_mode', 'none'),
                    repeat_config_json,
                    task_data.get('completion_rule', 'show_all'),
                    task_data.get('category', 'default'),
                    task_data.get('color', '#4A90E2'),
                    task_id
                ))

                # 更新任务详情
                cursor.execute('DELETE FROM task_details WHERE task_id=?', (task_id,))

                contact_name = task_data.get('contact_name')
                contact_phone = task_data.get('contact_phone')
                reference_url = task_data.get('reference_url')

                if contact_name or contact_phone or reference_url:
                    cursor.execute('''
                        INSERT INTO task_details 
                        (task_id, contact_name, contact_phone, reference_url, custom_data)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        task_id,
                        contact_name,
                        contact_phone,
                        reference_url,
                        json.dumps(task_data.get('custom_data', {}), ensure_ascii=False)
                    ))

                conn.commit()
                return True

        except Exception as e:
            print(f"更新任务时出错: {e}")
            return False

    def delete_task(self, task_id):
        """删除任务"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tasks WHERE id=?', (task_id,))
            cursor.execute('DELETE FROM task_details WHERE task_id=?', (task_id,))
            cursor.execute('DELETE FROM task_completions WHERE task_id=?', (task_id,))
            conn.commit()

    def mark_task_completed(self, task_id, completion_date=None, notes=None):
        """标记任务完成"""
        if completion_date is None:
            completion_date = date.today().isoformat()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO task_completions (task_id, completion_date, notes)
                VALUES (?, ?, ?)
            ''', (task_id, completion_date, notes))
            conn.commit()

    def get_tasks_for_date(self, target_date):
        """获取指定日期的所有任务"""
        from .task_manager import TaskManager
        task_manager = TaskManager(self)
        return task_manager.get_tasks_for_date(target_date)

    def get_task_by_id(self, task_id):
        """根据ID获取任务"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                cursor.execute('''
                    SELECT t.*, td.contact_name, td.contact_phone, td.reference_url, td.custom_data
                    FROM tasks t
                    LEFT JOIN task_details td ON t.id = td.task_id
                    WHERE t.id = ?
                ''', (task_id,))

                row = cursor.fetchone()
                if row:
                    task = dict(row)
                    # 解析JSON字段
                    if task['repeat_config']:
                        task['repeat_config'] = json.loads(task['repeat_config'])
                    if task.get('custom_data'):
                        task['custom_data'] = json.loads(task['custom_data'])
                    return task
                return None
        except Exception as e:
            print(f"获取任务时出错: {e}")
            return None

    def get_all_tasks(self):
        """获取所有任务 - 内存安全版本"""
        with self._lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    conn.row_factory = sqlite3.Row
                    cursor = conn.cursor()

                    cursor.execute('''
                        SELECT t.*, td.contact_name, td.contact_phone, td.reference_url, td.custom_data
                        FROM tasks t
                        LEFT JOIN task_details td ON t.id = td.task_id
                        WHERE t.is_active = 1
                        ORDER BY t.base_date, t.due_time
                    ''')

                    tasks = []
                    for row in cursor.fetchall():
                        try:
                            task = dict(row)
                            # 安全地解析JSON字段
                            if task['repeat_config']:
                                task['repeat_config'] = json.loads(task['repeat_config'])
                            else:
                                task['repeat_config'] = {}

                            if task.get('custom_data'):
                                task['custom_data'] = json.loads(task['custom_data'])
                            else:
                                task['custom_data'] = {}

                            tasks.append(task)
                        except json.JSONDecodeError as e:
                            print(f"JSON解析错误，跳过任务 {task.get('id', 'unknown')}: {e}")
                            continue

                    print(f"成功加载 {len(tasks)} 个任务")
                    return tasks

            except Exception as e:
                print(f"获取任务失败: {e}")
                return []

    def is_task_completed_on_date(self, task_id, target_date):
        """检查任务在指定日期是否已完成"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 1 FROM task_completions 
                WHERE task_id = ? AND completion_date = ?
            ''', (task_id, target_date.isoformat()))

            return cursor.fetchone() is not None
    
    def unmark_task_completed(self, task_id, target_date):
        """取消任务在指定日期的完成状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM task_completions 
                WHERE task_id = ? AND completion_date = ?
            ''', (task_id, target_date.isoformat()))
            conn.commit()
            return cursor.rowcount > 0
    
    def skip_task_on_date(self, task_id, skip_date):
        """跳过指定日期的任务"""
        if skip_date is None:
            skip_date = date.today()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO task_skips (task_id, skip_date)
                VALUES (?, ?)
            ''', (task_id, skip_date.isoformat()))
            conn.commit()
    
    def is_task_skipped_on_date(self, task_id, target_date):
        """检查任务在指定日期是否被跳过"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 1 FROM task_skips 
                WHERE task_id = ? AND skip_date = ?
            ''', (task_id, target_date.isoformat()))

            return cursor.fetchone() is not None
    
    def remove_task_skip(self, task_id, target_date):
        """移除指定日期的任务跳过状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM task_skips 
                WHERE task_id = ? AND skip_date = ?
            ''', (task_id, target_date.isoformat()))
            conn.commit()
            return cursor.rowcount > 0