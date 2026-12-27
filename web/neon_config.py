import os,re
from urllib.parse import urlsplit,unquote,parse_qs
u=urlsplit(os.environ['DATABASE_URL'])
if u.scheme not in ('postgres','postgresql') or not u.hostname or not u.username or not u.path.strip('/'):
    raise RuntimeError("Use a PostgreSQL connection string.")
local=u.hostname=='127.0.0.1' and not os.getenv("VERCEL")
if not local and (not u.hostname.endswith('.neon.tech') or not u.password):
    raise RuntimeError("Expected a Neon database URL.")
options={"sslmode":"disable" if local else "require","connect_timeout":12,"prepare_threshold":None}
if parse_qs(u.query).get("channel_binding")==["require"]:options["channel_binding"]="require"
database=dict(ENGINE="django.db.backends.postgresql",NAME=unquote(u.path[1:]),USER=unquote(u.username),
              PASSWORD=unquote(u.password or ""),HOST=u.hostname,PORT=u.port or 5432,OPTIONS=options,
              CONN_MAX_AGE=0,DISABLE_SERVER_SIDE_CURSORS=True)
hosts=[os.environ[k] for k in ("BYJ_HOST","VERCEL_URL","VERCEL_PROJECT_PRODUCTION_URL","VERCEL_BRANCH_URL") if os.getenv(k)]
if not hosts or any(not re.fullmatch(r"[a-zA-Z0-9.-]+",h) for h in hosts):raise RuntimeError("Missing or invalid Vercel hostname.")
