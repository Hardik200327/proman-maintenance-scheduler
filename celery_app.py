from celery import Celery
from dotenv import load_dotenv
import os
import ssl

load_dotenv()

redis_url = os.getenv("REDIS_URL")

celery = Celery(
    "tasks",
    broker=redis_url,
    backend=redis_url
)

celery.conf.broker_use_ssl = {
    "ssl_cert_reqs": ssl.CERT_NONE
}

celery.conf.redis_backend_use_ssl = {
    "ssl_cert_reqs": ssl.CERT_NONE
}