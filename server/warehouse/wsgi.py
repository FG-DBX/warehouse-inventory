"""
warehouse 项目的 WSGI 配置。

把 WSGI 应用暴露为模块级变量 ``application``。

文档：https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse.settings')

application = get_wsgi_application()
