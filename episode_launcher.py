#!/usr/bin/env python3
"""Select private 3DCP Show HTML by main EP number, not mini-series title."""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path
PATTERN=re.compile(r'^3DCP_EP[_-]?(\d{2,})(?=$|[ _.:\-])',re.I)
SHOW=re.compile(r'(?:^|[ _.:\-])Show(?=$|[ _.:\-(])',re.I)
PUBLIC=re.compile(r'(?:^|[ _.:\-])(?:public|pub|web|git|backup|bak)(?=$|[ _.:\-(])',re.I)

def candidate(path):
    if path.suffix.lower()!='.html': return None
    m=PATTERN.match(path.stem)
    if not m: return None
    rest=path.stem[m.end():]
    if not SHOW.search(rest) or PUBLIC.search(rest): return None
    # Compare unbounded decimal strings (including leading zeros).
    number=m.group(1).lstrip('0') or '0'
    try: stamp=path.stat().st_mtime_ns
    except OSError: return None
    return len(number),number,stamp,str(path)

def select(roots):
    best=None
    for root in roots:
        for directory,dirs,files in os.walk(root,followlinks=False):
            dirs[:]=[d for d in dirs if not d.startswith('.') and d.lower() not in ('update_backups','backup','backups','node_modules','__pycache__')]
            for name in files:
                p=Path(directory)/name
                key=candidate(p)
                if key is not None and (best is None or key>best[0]): best=(key,p)
    return best[1] if best else None

def config_roots(path):
    """Read existing directory strings only from plausible search-path keys."""
    if not path.is_file(): return []
    data=json.loads(path.read_text(encoding='utf-8'))
    roots=[]
    def visit(obj, path_context=False):
        if isinstance(obj,dict):
            for k,v in obj.items():
                norm=re.sub(r'[^a-z]','',k.lower())
                good=any(x in norm for x in ('directory','directories','folder','folders','root','searchpath','searchdir','scanpath','scanroot','showpath','episodepath','basepath')) or norm in ('path','paths','dir','dirs','search','scan')
                bad=any(x in norm for x in ('browser','output','export','executable','launcher','install','config','binary'))
                visit(v,(good or path_context) and not bad)
        elif isinstance(obj,list):
            for v in obj: visit(v,path_context)
        elif path_context and isinstance(obj,str) and obj.strip():
            p=Path(os.path.expandvars(obj)).expanduser()
            if not p.is_absolute(): p=path.parent/p
            if p.is_dir() and p.resolve()!=Path('/') and p.resolve()!=Path.home(): roots.append(p.resolve())
    visit(data)
    return list(dict.fromkeys(roots))

def browser_open(path):
    for name in ('librewolf','firefox','xdg-open'):
        exe=shutil.which(name)
        if exe:
            subprocess.Popen([exe,str(path)],start_new_session=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            return
    raise RuntimeError('No LibreWolf, Firefox or xdg-open found.')

def choose_root():
    import tkinter as tk
    from tkinter import filedialog
    root=tk.Tk();root.withdraw()
    try: return filedialog.askdirectory(title='Choose the folder containing your 3DCP Show HTML episodes',mustexist=True)
    finally: root.destroy()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config',type=Path,required=True)
    ap.add_argument('--root',action='append',type=Path,help='Explicit episode search folder; can repeat')
    ap.add_argument('--choose-root',action='store_true',help='Choose and remember an episode folder')
    ap.add_argument('--dry-run',action='store_true',help='Print chosen file without opening browser')
    a=ap.parse_args(); override=a.config.with_name(a.config.stem+'.fgp-roots.json')
    try:
        if a.root: roots=[p.expanduser().resolve() for p in a.root]
        elif a.choose_root:
            chosen=choose_root()
            if not chosen: return 1
            roots=[Path(chosen).resolve()]; override.write_text(json.dumps([str(p) for p in roots],indent=2)+'\n')
        elif override.exists(): roots=[Path(s).expanduser().resolve() for s in json.loads(override.read_text())]
        else: roots=config_roots(a.config)
        if not roots and not a.dry_run:
            chosen=choose_root()
            if not chosen: raise RuntimeError('No episode folder selected.')
            roots=[Path(chosen).resolve()];override.write_text(json.dumps([str(p) for p in roots],indent=2)+'\n')
        if not roots or any(not p.is_dir() or p==Path('/') for p in roots): raise RuntimeError('No valid episode directory. Run 3DCP_BCLaunch.sh --choose-root or --root /path/to/episodes.')
        print('Search roots:', *(str(p) for p in roots), sep='\n  ',file=sys.stderr)
        match=select(roots)
        if not match: raise RuntimeError('No matching 3DCP_EP<number> … Show.html in these folders. Check the directory and name.')
        print(match,flush=True)
        if not a.dry_run: browser_open(match)
        return 0
    except (OSError,ValueError,RuntimeError,TypeError) as e:
        print('FGP:',e,file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())
