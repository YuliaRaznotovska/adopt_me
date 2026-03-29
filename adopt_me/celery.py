import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'adopt_me.settings')

app = Celery('adopt_me')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()