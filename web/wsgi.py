import os
os.environ.update(BYJ_CLOUD="1",BYJ_HTTPS="1")
os.environ.setdefault("BYJ_HOST",os.getenv("VERCEL_PROJECT_PRODUCTION_URL") or os.getenv("VERCEL_URL",""))
import BeforeYouJoin
from django.core.wsgi import get_wsgi_application
app=get_wsgi_application()
application=app
