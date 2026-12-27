"""Extract only packaged browser resources during build."""
from pathlib import Path
import BeforeYouJoin as b
def export():
    dest=Path(__file__).resolve().parent/'browser_assets'
    dest.mkdir(exist_ok=True)
    for name in set(b.TEXT_ASSETS)|set(b.archive().namelist()):
        path=(dest/name).resolve()
        if dest not in path.parents:raise ValueError("Unexpected asset path")
        if name.endswith('/'):continue
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(b.content(name))
if __name__=="__main__":
    export()
    b.settings.STATICFILES_DIRS=[b.BASE_DIR/"browser_assets"]
    b.call_command("collectstatic",interactive=False,verbosity=0)
