"""
warehouse 项目的 ASGI 配置。

把 ASGI 应用暴露为模块级变量 ``application``。

文档：https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse.settings')

application = get_asgi_application()
