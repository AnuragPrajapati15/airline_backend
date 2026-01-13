import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "airline_backend.settings")

app = Celery("airline_backend")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
