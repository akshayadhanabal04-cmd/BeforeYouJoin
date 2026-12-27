"""Local recovery launcher. Never run the old project's code or change its files."""
import os, sys, shutil, secrets, sqlite3, subprocess, webbrowser, threading, time, socket, tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = 'BeforeYouJoin.sqlite3'
USAGE = DB+'.usage.sqlite3'
PORT = 8026
DEFAULT = Path(r'D:\BeforeYouJoinFresh\BeforeYouJoinFresh')
URL = f'http://127.0.0.1:{PORT}'
def stop(msg):
    raise SystemExit(msg)
def run(*args):
    subprocess.run([sys.executable,'-B','-S','-X','utf8',str(ROOT/'BeforeYouJoin.py'),*args],cwd=ROOT,check=True)
def reader(p):
    if not p.is_file() or not p.stat().st_size:
        stop(f'No usable {p.name} here. Select the folder containing the original database.')
    if any(Path(str(p)+ext).exists() for ext in ('-wal','-shm','-journal')):
        stop('Database side files detected. Close the old app cleanly first. Do not delete any database files.')
    return sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def counts(p):
    with closing(reader(p)) as c:
        if c.execute('PRAGMA quick_check').fetchone()!=('ok',):
            stop('Database check failed. Keep the original folder and try another backup.')
        tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {'auth_user','byj_accounts_savedcase','django_admin_log','django_session','django_content_type'}<=tables:
            stop('This database is missing required tables. Choose an existing BeforeYouJoin folder.')
        fields={r[1] for r in c.execute('PRAGMA table_info(byj_accounts_savedcase)')}
        if not set('id owner_id company domain events result rank version updated'.split())<=fields:
            stop('Incompatible saved-case schema. No migration was attempted.')
        return tuple(c.execute(q).fetchone()[0] for q in ('SELECT count(*) FROM auth_user',
             'SELECT count(*) FROM byj_accounts_savedcase','SELECT count(*) FROM auth_user WHERE is_superuser AND is_active'))
def report(n):
    print(f'Accounts: {n[0]}   Saved cases across all accounts: {n[1]}   Active administrators: {n[2]}')
def copydb(src,dst):
    stamp=lambda: (src.stat().st_size,src.stat().st_mtime_ns)
    before=stamp()
    with closing(reader(src)) as old, closing(sqlite3.connect(dst)) as new:
        old.backup(new)
        if new.execute('PRAGMA quick_check').fetchone()!=('ok',): stop('Copy check failed.')
    if before!=stamp(): stop('Source changed. Stop the old server before importing.')
def restore(folder,include_env):
    folder=folder.resolve()
    if folder==ROOT: stop('Select the old folder, separate from this recovery copy.')
    expected=counts(folder/DB)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        stage=Path(temp)
        copydb(folder/DB,stage/DB)
        if counts(stage/DB)!=expected: stop('Counts did not match. No files imported.')
        if (folder/USAGE).is_file():
            copydb(folder/USAGE,stage/USAGE)
        if include_env:
            shutil.copyfile(folder/'.env',stage/'.env')
        # Create exclusively, with the main database last. Never replace a file.
        added=[]
        try:
            for name in (USAGE,'.env',DB):
                if not (stage/name).is_file(): continue
                target=ROOT/name
                with target.open('xb') as out:
                    added.append(target)
                    with (stage/name).open('rb') as source: shutil.copyfileobj(source,out)
                if os.name=='posix': target.chmod(0o600)
            if counts(ROOT/DB)!=expected: stop('Verification failed.')
        except BaseException:
            for p in added: p.unlink(missing_ok=True)
            raise
    print('Verified the local copy. Your original folder was left in place.')
def setup():
    if (ROOT/DB).exists():
        report(counts(ROOT/DB))
        return
    if (ROOT/USAGE).exists(): stop('Usage log found without the main database. Extract into a new empty folder.')
    print('\nStop the previous server first. Use a private folder outside cloud sync.')
    print('To recover accounts and saved cases, press Enter for this source folder:')
    print(DEFAULT)
    print('Or paste a different source folder. Type NEW only for a blank project.')
    answer=input('Source folder [Enter = listed path]: ').strip().strip('"')
    if answer.upper()=='NEW':
        if input('Create an empty local database? Type NEW to confirm: ').strip().upper()!='NEW': stop('Cancelled.')
        return
    src=Path(answer).expanduser() if answer else DEFAULT
    totals=counts(src/DB)
    report(totals)
    if not totals[1]:
        print('This file has no saved cases. If you expected cases, answer N and check another project folder.')
    print('Only cases saved to an account are stored here. Guest tabs cannot be imported.')
    if input('Copy this database and any usage log into the recovery folder? [Y/N] ').strip().lower() not in ('y','yes'):
        stop('Cancelled. Start again to select another folder.')
    use_env=False
    if (src/'.env').is_file() and not (ROOT/'.env').exists():
        use_env=input('Also copy the private .env (including API keys) locally? [Y/N] ').strip().lower() in ('y','yes')
    restore(src,use_env)
    report(counts(ROOT/DB))
def launch():
    if sys.version_info<(3,10): stop('Use Python 3.10 or newer.')
    if os.getenv('BYJ_HTTPS')=='1': stop('Only local development is supported.')
    os.chdir(ROOT)
    print('BeforeYouJoin | Phase 4 recovery | local only',flush=True)
    with socket.socket() as sock:
        try: sock.bind(('127.0.0.1',PORT))
        except OSError: stop(f'Port {PORT} is busy. Close the previous recovery server first.')
    run('--check')
    setup()
    if not (ROOT/'.env').exists():
        with (ROOT/'.env').open('x',encoding='utf-8') as f:
            f.write('BYJ_SECRET_KEY='+secrets.token_urlsafe(64)+'\nGEMINI_API_KEY=\n')
    if not (ROOT/DB).exists():
        print('Create your first local administrator. Password typing is hidden.',flush=True)
        run('--create-admin')
    elif not counts(ROOT/DB)[2]:
        if input('No active administrator found. Create one here? [Y/N] ').strip().lower() in ('y','yes'):
            run('--create-admin')
    print(f'\nSign in at {URL}/account/sign-in/\nWorkspace {URL}/review/\nAdmin dashboard {URL}/overview/\nPress Ctrl+C to stop.',flush=True)
    def show():
        import urllib.request
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(60):
            time.sleep(.4)
            try:
                with opener.open(URL+'/review/',timeout=1) as response:
                    if b'Phase 4' not in response.read(): return
            except OSError: continue
            webbrowser.open(URL+'/account/sign-in/')
            return
    threading.Thread(target=show,daemon=True).start()
    run('--port',str(PORT),'--no-reload')
if __name__=='__main__':
    try: launch()
    except (KeyboardInterrupt,EOFError): print('\nStopped.')
    except (OSError,sqlite3.Error,subprocess.CalledProcessError) as e:
        stop(f'Could not complete startup: {e}. Keep the original folder intact.')
