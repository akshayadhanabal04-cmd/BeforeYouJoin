"""Vercel imports manage for static settings. wsgi.py configures the live app."""
import os
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
WSGI_APPLICATION = "wsgi.application"
STATIC_URL = "/static/"
STATIC_ROOT = str(base / "staticfiles")
STATICFILES_DIRS = [str(base / "browser_assets")]
INSTALLED_APPS = ["django.contrib.staticfiles", "django.contrib.admin.apps.SimpleAdminConfig",
                  "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.messages",
                  "django.contrib.sessions"]

def main():
    if len(sys.argv) == 1 or sys.argv[1] == "collectstatic":
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "manage")
        if len(sys.argv) > 1 and not (base / "browser_assets").is_dir():
            import subprocess
            env = os.environ.copy()
            env.pop("DJANGO_SETTINGS_MODULE", None)
            subprocess.run([sys.executable, str(base / "assets.py")], env=env, check=True)
    else:
        import cloud
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
