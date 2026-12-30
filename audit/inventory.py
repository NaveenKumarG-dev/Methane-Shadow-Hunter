"""Inventory project inputs without storing credentials, local config contents or generated dependencies."""
from pathlib import Path
import subprocess,ast,csv,json,hashlib,sys,importlib.metadata as meta
from packaging.requirements import Requirement
out=Path(__file__).resolve().parent
root=out.parent
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
tracked=set(git('ls-files').splitlines())
extras={p.relative_to(root).as_posix() for name in ['reports','documentations','.vscode'] for p in (root/name).rglob('*') if p.is_file()}
modules={}
with (out/'inventory.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f)
    w.writerow(['path','in_git','bytes','lines_if_text','sha256','top_level_classes_and_functions'])
    for name in sorted(tracked|extras):
        p=root/name
        b=p.read_bytes()
        symbols=[]
        if name.endswith('.py'):
            code=b.decode('utf-8-sig')
            tree=ast.parse(code)
            compile(code,name,'exec')
            symbols=[f'{n.name}@{n.lineno}' for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
            modules[name]=sorted({m for n in ast.walk(tree) for m in ([n.module or ''] if isinstance(n,ast.ImportFrom) else [a.name for a in n.names] if isinstance(n,ast.Import) else []) if m})
        w.writerow([name,int(name in tracked),len(b),len(b.splitlines()) if not name.endswith('tif') else '',hashlib.sha256(b).hexdigest(),' '.join(symbols)])
deps={}
for line in (root/'requirements.txt').read_text().splitlines():
    if not line or line.startswith('#'):continue
    q=Requirement(line)
    try:v=meta.version(q.name)
    except meta.PackageNotFoundError:v=None
    deps[str(q)]=[v,bool(v and v in q.specifier)]
js=root/'frontend'
lock=json.loads((js/'package-lock.json').read_text())['packages']
node={}
for k in lock['']['dependencies']|lock['']['devDependencies']:
    p=js/'node_modules'/k/'package.json'
    node[k]=[lock['node_modules/'+k]['version'],json.loads(p.read_text(encoding='utf8'))['version'] if p.exists() else None]
r=dict(revision=git('rev-parse','HEAD'),tracked=len(tracked),ignored_docs_and_outputs=len(extras),
    private_env_files_excluded=[p for p in ['.env','server/.env','src/.env'] if (root/p).exists()],
    python=sys.version,python_compiled=len(modules),python_declared_and_installed=deps,
    node=subprocess.check_output(['node','-v'],text=True).strip(),node_locked_installed=node,
    npm_lock_entries_excluding_root=len(lock)-1,npm_with_integrity=sum('integrity' in obj for obj in lock.values()),
    npm_deprecated=[name for name,obj in lock.items() if 'deprecated' in obj],
    import_references=modules)
(out/'environment.json').write_text(json.dumps(r,indent=2))
print({k:v for k,v in r.items() if k!='import_references'})
