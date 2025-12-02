#!/usr/bin/env python3
"""
稳定性测试脚本
"""

import sys
import os
import time
from datetime import date, timedelta

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.database import DatabaseManager


def test_database_operations():
    """测试数据库操作稳定性"""
    print("开始数据库稳定性测试...")

    db = DatabaseManager("test_stability.db")

    # 测试添加任务
    for i in range(100):
        try:
            task_data = {
                'title': f'测试任务 {i}',
                'description': f'这是第 {i} 个测试任务的描述',
                'base_date': date.today() + timedelta(days=i % 30),
                'due_time': '09:00',
                'repeat_mode': 'none',
                'category': '测试'
            }

            task_id = db.add_task(task_data)
            if task_id:
                print(f"✓ 成功添加任务 {i} (ID: {task_id})")
            else:
                print(f"✗ 添加任务 {i} 失败")

        except Exception as e:
            print(f"✗ 添加任务 {i} 时发生错误: {e}")

    # 测试查询任务
    try:
        tasks = db.get_all_tasks()
        print(f"✓ 成功查询到 {len(tasks)} 个任务")
    except Exception as e:
        print(f"✗ 查询任务时发生错误: {e}")

    print("数据库稳定性测试完成")


def test_memory_usage():
    """测试内存使用情况"""
    print("开始内存使用测试...")

    import psutil
    import gc

    process = psutil.Process()

    initial_memory = process.memory_info().rss / 1024 / 1024
    print(f"初始内存使用: {initial_memory:.2f} MB")

    # 模拟多次操作
    for i in range(50):
        db = DatabaseManager("test_memory.db")

        # 执行一些操作
        tasks = db.get_all_tasks()

        # 强制垃圾回收
        db = None
        gc.collect()

        if i % 10 == 0:
            current_memory = process.memory_info().rss / 1024 / 1024
            print(f"循环 {i}: 内存使用 {current_memory:.2f} MB")

    final_memory = process.memory_info().rss / 1024 / 1024
    print(f"最终内存使用: {final_memory:.2f} MB")
    print(f"内存增长: {final_memory - initial_memory:.2f} MB")


if __name__ == "__main__":
    print("智能桌面日历 - 稳定性测试")
    print("=" * 50)

    try:
        test_database_operations()
        print()
        test_memory_usage()

        print("\n所有测试完成！")
        input("按回车键退出...")

    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        import traceback

        traceback.print_exc()
        input("按回车键退出...")