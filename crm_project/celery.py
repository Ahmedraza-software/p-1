import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crm_project.settings')

app = Celery('crm_project')
# broker URL should be provided as env var CELERY_BROKER_URL, defaults to redis
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
