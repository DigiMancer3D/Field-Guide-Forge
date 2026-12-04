#!/usr/bin/env python3
"""Launch/reuse Relay Desk without installing dependencies on normal launch."""
import argparse, fcntl, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request
from urllib.parse import quote
HERE=Path(__file__).resolve().parent
FGF=HERE.parent.parent
QT_PROBE='from PyQt6.QtWebEngineWidgets import QWebEngineView'
LINK=re.compile(r'http://127\.0\.0\.1:\d+/fgf-relay/[A-Za-z0-9_-]{43}/')
OPENER=build_opener(ProxyHandler({}))

def xdg(key,default):
    p=Path(os.environ.get(key,''));return p if p.is_absolute() else Path.home()/default

def state_dir():
    p=xdg('XDG_RUNTIME_DIR','.cache')/'fgf-relay-managed';p.mkdir(mode=0o700,parents=True,exist_ok=True)
    if p.is_symlink() or p.stat().st_uid!=os.getuid(): raise RuntimeError('Unsafe Relay Desk state directory.')
    p.chmod(0o700);return p

def atomic_json(path,obj):
    tmp=path.with_suffix('.tmp');fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w') as f: json.dump(obj,f)
    tmp.replace(path)

def identity(pid):
    try:
        s=Path(f'/proc/{pid}/stat').read_text().rsplit(')',1)[1].split()
        if s[0]=='Z': return None
        return s[19]
    except (OSError,IndexError): return None

def alive(record):
    try: return int(record['pid'])>1 and record['birth'] is not None and identity(record['pid'])==record['birth']
    except (KeyError,ValueError,TypeError): return False

def load_record(p):
    try: return json.loads(p.read_text())
    except (OSError,ValueError): return {}

def reachable(link):
    if not isinstance(link,str) or not LINK.fullmatch(link): return False
    try:
        with OPENER.open(Request(link,method='HEAD'),timeout=0.8) as r: return r.status==200
    except OSError: return False

def python_for_relay(setup=False):
    system='/usr/bin/python3';runtime=xdg('XDG_DATA_HOME','.local/share')/'fgf-companions/relay-qt';venv=str(runtime/'bin/python')
    def probe(p):
        try:return subprocess.run([p,'-I','-c',QT_PROBE],capture_output=True,timeout=15).returncode==0
        except (OSError,subprocess.TimeoutExpired):return False
    for p in (system,venv):
        if probe(p): return p
    if not setup: raise RuntimeError('Qt WebEngine is not available. Open FGF Companion Setup and use Set up & open Relay Desk once, or run FGF_Relay_Desk.sh --setup in Konsole.')
    # Setup is opt-in only. Never install from a browser or ordinary SBC launch.
    subprocess.run([system,'-m','venv',str(runtime)],check=True)
    subprocess.run([venv,'-m','pip','--isolated','install','--only-binary=:all:','--timeout','20','--retries','1','PyQt6-WebEngine'],check=True)
    if not probe(venv): raise RuntimeError('Qt installation completed but the import probe failed.')
    return venv

def ensure(document,setup=False):
    d=state_dir();path=d/'state.json'
    with (d/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        record=load_record(path)
        if alive(record):
            if reachable(record.get('link')): return record,False
            raise RuntimeError('Managed Relay Desk is running but not responding. Use --stop before restarting it.')
        # An unmanaged older instance cannot be safely adopted without its token.
        for p in Path('/proc').iterdir():
            if not p.name.isdigit(): continue
            try:
                if p.stat().st_uid==os.getuid() and str(HERE/'relay_desk.py') in (p/'cmdline').read_bytes().decode(errors='replace').split('\0') and identity(int(p.name)):
                    raise RuntimeError('An older Relay Desk is running. Stop it in its original Konsole window once, then launch again.')
            except OSError: continue
        py=python_for_relay(setup)
        log=d/'relay.log';fd=os.open(log,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as output:
            proc=subprocess.Popen([py,'-I',str(HERE/'relay_desk.py'),'--show-window',str(document)],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
        record={'pid':proc.pid,'birth':identity(proc.pid),'document':str(document),'link':''}
        atomic_json(path,record)
        try:
            for _ in range(100):
                if proc.poll() is not None: raise RuntimeError('Relay Desk could not start. See '+str(log))
                m=LINK.search(log.read_text(errors='replace'))
                if m and reachable(m.group(0)):
                    record['link']=m.group(0);atomic_json(path,record);return record,True
                time.sleep(.15)
            raise RuntimeError('Relay Desk startup did not report a ready connection. See '+str(log))
        except BaseException:
            if alive(record):proc.terminate()
            path.unlink(missing_ok=True);raise

def stop():
    d=state_dir();p=d/'state.json'
    with (d/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);r=load_record(p)
        if alive(r):
            os.kill(r['pid'],signal.SIGTERM)
            for _ in range(50):
                if not alive(r): break
                time.sleep(.1)
            if alive(r): raise RuntimeError('Relay Desk did not stop; state retained. Check its process.')
        p.unlink(missing_ok=True)

def open_doc(document,record):
    # Existing same-document hosted link retains the original automatic connection.
    link=record['link'] if str(document)==record['document'] else document.as_uri()+'#fgf-relay='+quote(record['link'],safe='')
    for name in ('librewolf','firefox','xdg-open'):
        exe=shutil.which(name)
        if exe:
            subprocess.Popen([exe,link],start_new_session=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return
    raise RuntimeError('No supported browser opener found.')

def dialog(record,new):
    import tkinter as tk
    from tkinter import ttk
    root=tk.Tk();root.title('FGF Relay Desk');root.minsize(460,155)
    frame=ttk.Frame(root,padding=15);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='Relay Desk started' if new else 'Existing Relay Desk reused',font=('TkDefaultFont',14,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Copy the private connection link, return to your existing FGF tab and paste it into Relay Controller → Connect. No new FGF tab is needed.',wraplength=430).pack(anchor='w',pady=8)
    status=tk.StringVar(value='')
    def copy():
        root.clipboard_clear();root.clipboard_append(record['link']);root.update();status.set('Copied. Keep this window open until pasted.')
    def stop_now():
        try:stop();root.destroy()
        except RuntimeError as e:status.set(str(e))
    row=ttk.Frame(frame);row.pack(fill='x');ttk.Button(row,text='Copy connection link',command=copy).pack(side='left');ttk.Button(row,text='Close dialog',command=root.destroy).pack(side='left',padx=5);ttk.Button(row,text='Stop Relay Desk',command=stop_now).pack(side='right')
    ttk.Label(frame,textvariable=status,wraplength=430).pack(anchor='w',pady=5);root.mainloop()

def message_error(message):
    print(message,file=sys.stderr)
    if os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'):
        try:
            import tkinter as tk
            from tkinter import messagebox
            r=tk.Tk();r.withdraw();messagebox.showerror('FGF Relay Desk',message,parent=r);r.destroy()
        except Exception:pass

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--document',type=Path,default=FGF/'index.html');ap.add_argument('--open-document',action='store_true');ap.add_argument('--setup',action='store_true');ap.add_argument('--stop',action='store_true');ap.add_argument('--status',action='store_true');ap.add_argument('--print-link',action='store_true');ap.add_argument('--uri',choices=['fgf-relay://open','fgf-relay://open/']);a=ap.parse_args()
    try:
        if a.uri and (a.setup or a.stop or a.open_document or a.print_link or a.status):raise RuntimeError('Invalid protocol request.')
        if a.stop:stop();return 0
        if a.status:
            r=load_record(state_dir()/'state.json');ok=alive(r) and reachable(r.get('link'));print('Relay Desk ready' if ok else 'Relay Desk not running');return 0 if ok else 1
        doc=a.document.expanduser().resolve()
        if not doc.is_file() or doc.suffix.lower() not in ('.html','.htm'):raise RuntimeError('Choose an existing FGF HTML document.')
        if a.uri:
            # Explicit native approval: a website cannot silently launch a local process.
            import tkinter as tk
            from tkinter import messagebox
            r=tk.Tk();r.withdraw();ok=messagebox.askyesno('FGF Relay Desk','Open or reuse the local Relay Desk for Field Guide Forge?',parent=r);r.destroy()
            if not ok:return 0
        record,new=ensure(doc,a.setup)
        if a.print_link:print(record['link']);return 0
        if a.open_document:open_doc(doc,record);return 0
        dialog(record,new);return 0
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError,ImportError) as e:message_error(str(e));return 1
if __name__=='__main__':sys.exit(main())
