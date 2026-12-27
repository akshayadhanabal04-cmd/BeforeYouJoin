"""Start the project from the downloaded ZIP without manual extraction."""
import hashlib, subprocess, sys, tempfile, zipfile
from pathlib import Path

def launch():
    if sys.version_info < (3,10):
        sys.exit("Use Python 3.10 or later.")
    source=Path(sys.argv[0]).resolve()
    if source.is_dir() or source.name=='__main__.py':
        root=source if source.is_dir() else source.parent
    else:
        root=Path.home()/'BeforeYouJoin-Restored'
        print("Recovery folder:",root,flush=True)
        with zipfile.ZipFile(source) as archive:
            manifest=archive.read('SHA256SUMS.txt')
            def verify(folder):
                if (folder/'SHA256SUMS.txt').read_bytes()!=manifest:
                    sys.exit("A different version already exists. No files were replaced.")
                for line in manifest.decode().splitlines():
                    digest,name=line.split('  ',1)
                    f=folder/name
                    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
                        sys.exit("A project file differs: "+name+". Nothing was overwritten. Use Start.py directly if you edited your project.")
            if root.exists():
                if not (root/'SHA256SUMS.txt').is_file():
                    sys.exit('The recovery folder is already in use. Nothing was replaced. Extract this ZIP into another empty folder and run Start.py.')
                print("Checking the existing recovery copy...",flush=True)
                verify(root)
            else:
                print("Unpacking and checking the project. Please wait...",flush=True)
                with tempfile.TemporaryDirectory(dir=root.parent) as temp:
                    new=Path(temp)/'project'
                    archive.extractall(new)
                    verify(new)
                    new.rename(root)
    if sys.argv[1:]==['--test']:
        command=['BeforeYouJoin.py','--test']
    else:
        command=['Start.py']
    return subprocess.call([sys.executable,'-B','-S','-X','utf8',*command],cwd=root)
if __name__=='__main__':
    try: sys.exit(launch())
    except KeyboardInterrupt: print('Stopped.')
    except (OSError,zipfile.BadZipFile) as exc: sys.exit('Could not open the recovery copy. '+str(exc))
