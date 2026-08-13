import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE','codelens_backend.settings')
app=Celery('codelens_backend')
app.config_from_object('django.conf:settings',namespace='CELERY')
app.autodiscover_tasks()