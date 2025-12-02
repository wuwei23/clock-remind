from datetime import date, timedelta
import json
from pathlib import Path


class WorkdayCalculator:
    def __init__(self):
        self.weekends = [5, 6]  # 周六、周日
        self.holidays = self.load_holidays()

    def load_holidays(self):
        """加载节假日配置"""
        holidays_file = Path("holidays.json")
        if holidays_file.exists():
            with open(holidays_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def is_workday(self, check_date):
        """检查是否为工作日"""
        # 周末判断
        if check_date.weekday() in self.weekends:
            return False

        # 节假日判断
        date_str = check_date.isoformat()
        for holiday in self.holidays:
            if holiday['date'] == date_str:
                return not holiday['is_workday']

        return True

    def get_monthly_workdays(self, year, month, count=None):
        """获取某月的所有工作日或前N个工作日"""
        workdays = []
        current_date = date(year, month, 1)

        # 遍历整个月
        while current_date.month == month:
            if self.is_workday(current_date):
                workdays.append(current_date)
            current_date += timedelta(days=1)

        # 如果指定了数量，返回前N个
        if count is not None:
            return workdays[:count]

        return workdays

    def get_quarterly_workdays(self, year, quarter, count=None):
        """获取季度的前N个工作日"""
        start_month = (quarter - 1) * 3 + 1
        workdays = []

        for month in range(start_month, start_month + 3):
            month_workdays = self.get_monthly_workdays(year, month)
            workdays.extend(month_workdays)

        if count is not None:
            return workdays[:count]

        return workdays

    def get_yearly_workdays(self, year, count=None):
        """获取年度前N个工作日"""
        workdays = []

        for month in range(1, 13):
            month_workdays = self.get_monthly_workdays(year, month)
            workdays.extend(month_workdays)

        if count is not None:
            return workdays[:count]

        return workdays

    def add_holiday(self, holiday_date, is_workday=False, name=""):
        """添加节假日"""
        self.holidays.append({
            'date': holiday_date.isoformat(),
            'is_workday': is_workday,
            'name': name
        })

        # 保存到文件
        with open("holidays.json", 'w', encoding='utf-8') as f:
            json.dump(self.holidays, f, ensure_ascii=False, indent=2)