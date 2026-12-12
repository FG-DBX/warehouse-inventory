#!/usr/bin/env python
"""Django 命令行工具，用于执行项目管理任务。"""
import os
import sys

# Django/DRF 安装在本地 .pylibs 目录（未使用全局 Python），
# 因此把该目录加入模块搜索路径。
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PYLIBS = os.path.join(BASE_DIR, ".pylibs")
if os.path.isdir(PYLIBS):
    sys.path.insert(0, PYLIBS)


def main():
    """执行管理命令。"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
