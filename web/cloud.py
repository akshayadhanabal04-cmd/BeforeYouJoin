import os,sys,secrets
os.environ.update(BYJ_CLOUD="1",BYJ_HTTPS="1")
os.environ.setdefault("BYJ_HOST","setup.invalid")
os.environ.setdefault("BYJ_SECRET_KEY",secrets.token_urlsafe(64))
import BeforeYouJoin as b
from django.core.management import call_command
if __name__=="__main__":
    call_command("migrate",interactive=False,verbosity=0)
    call_command("createcachetable",verbosity=0)
    call_command("check")
    if not b.get_user_model().objects.filter(is_superuser=True,is_active=True).exists():
        print("Create your cloud administrator. This does not change local accounts.")
        call_command("createsuperuser")
    print("Cloud schema and administrator ready.")
