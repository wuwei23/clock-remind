from datetime import date, timedelta, datetime
from .workday_calculator import WorkdayCalculator


class TaskManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.workday_calculator = WorkdayCalculator()

    def get_tasks_for_date(self, target_date):
        """获取指定日期的所有任务（包括重复任务）"""
        all_tasks = self.db.get_all_tasks()
        tasks_for_date = []

        for task in all_tasks:
            if self.should_task_appear_on_date(task, target_date):
                # 检查任务是否已完成
                task['completed'] = self.db.is_task_completed_on_date(task['id'], target_date)
                tasks_for_date.append(task)

        # 按时间排序
        tasks_for_date.sort(key=lambda x: (
            x['due_time'] if x['due_time'] else '23:59',
            x['title']
        ))

        return tasks_for_date

    def should_task_appear_on_date(self, task, target_date):
        """判断任务是否应该在指定日期出现"""
        # 检查任务是否被跳过
        if self.db.is_task_skipped_on_date(task['id'], target_date):
            return False
            
        base_date = date.fromisoformat(task['base_date'])
        repeat_mode = task['repeat_mode']

        # 单次任务
        if repeat_mode == 'none':
            return base_date == target_date

        # 每日重复
        elif repeat_mode == 'daily':
            return True

        # 每个工作日重复
        elif repeat_mode == 'daily_workday':
            return self.workday_calculator.is_workday(target_date)

        # 每周重复
        elif repeat_mode == 'weekly':
            repeat_config = task.get('repeat_config', {})
            weekdays = repeat_config.get('weekdays', [base_date.weekday()])
            return target_date.weekday() in weekdays

        # 每月固定日期重复
        elif repeat_mode == 'monthly_fixed':
            repeat_config = task.get('repeat_config', {})
            days = repeat_config.get('days', [base_date.day])
            return target_date.day in days

        # 每月前N个工作日
        elif repeat_mode == 'monthly_workdays':
            repeat_config = task.get('repeat_config', {})
            count = repeat_config.get('count', 5)

            workdays = self.workday_calculator.get_monthly_workdays(
                target_date.year, target_date.month, count
            )

            return target_date in workdays

        # 每旬重复 (1, 11, 21号)
        elif repeat_mode == 'monthly_tenday':
            return target_date.day in [1, 11, 21]

        # 季度重复
        elif repeat_mode == 'quarterly':
            repeat_config = task.get('repeat_config', {})
            quarter = (target_date.month - 1) // 3 + 1
            base_quarter = (base_date.month - 1) // 3 + 1

            if quarter != base_quarter:
                return False

            rule_type = repeat_config.get('type', 'first_month_last_day')

            if rule_type == 'first_month_last_day':
                # 季度第一个月最后一天
                first_month = (quarter - 1) * 3 + 1
                last_day = self.get_last_day_of_month(target_date.year, first_month)
                return target_date == last_day

            elif rule_type == 'second_month_first_day':
                # 季度第二个月第一天
                second_month = (quarter - 1) * 3 + 2
                return target_date == date(target_date.year, second_month, 1)

            elif rule_type == 'first_workdays':
                # 季度初N个工作日
                count = repeat_config.get('count', 5)
                workdays = self.workday_calculator.get_quarterly_workdays(
                    target_date.year, quarter, count
                )
                return target_date in workdays

        # 年度重复
        elif repeat_mode == 'yearly_workdays':
            repeat_config = task.get('repeat_config', {})
            count = repeat_config.get('count', 10)

            workdays = self.workday_calculator.get_yearly_workdays(
                target_date.year, count
            )

            return target_date in workdays

        return False

    def get_last_day_of_month(self, year, month):
        """获取月份的最后一天"""
        if month == 12:
            return date(year, 12, 31)
        else:
            return date(year, month + 1, 1) - timedelta(days=1)

    def complete_task_on_date(self, task_id, target_date, notes=None):
        """在指定日期完成任务"""
        self.db.mark_task_completed(task_id, target_date.isoformat(), notes)

        # 处理智能完成规则
        task = next((t for t in self.db.get_all_tasks() if t['id'] == task_id), None)
        if task and task.get('completion_rule') == 'skip_remaining':
            self.skip_future_occurrences(task_id, target_date)
    
    def uncomplete_task_on_date(self, task_id, target_date):
        """在指定日期取消任务完成状态"""
        return self.db.unmark_task_completed(task_id, target_date)

    def skip_future_occurrences(self, task_id, completion_date):
        """跳过未来的任务出现（智能完成）"""
        task = next((t for t in self.db.get_all_tasks() if t['id'] == task_id), None)
        if not task:
            return

        repeat_mode = task['repeat_mode']

        if repeat_mode in ['monthly_workdays', 'monthly_tenday', 'quarterly', 'yearly_workdays']:
            # 对于这些模式，标记完成当前周期内的所有未来日期
            if repeat_mode == 'monthly_workdays':
                workdays = self.workday_calculator.get_monthly_workdays(
                    completion_date.year, completion_date.month
                )
                for workday in workdays:
                    if workday > completion_date:
                        self.db.mark_task_completed(task_id, workday.isoformat(), "自动完成")

            elif repeat_mode == 'monthly_tenday':
                tendays = [1, 11, 21]
                for day in tendays:
                    if day > completion_date.day:
                        future_date = date(completion_date.year, completion_date.month, day)
                        self.db.mark_task_completed(task_id, future_date.isoformat(), "自动完成")

            # 其他模式的实现类似...