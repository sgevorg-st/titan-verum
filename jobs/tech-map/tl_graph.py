# Import graph of titan-lens (src/ and packages/), one unit per src/lib folder, package, app area or api route group.
import os, re, sys, json, collections
R=os.path.expanduser('~/work/st/titan-lens')
IMP=re.compile(r'''(?:from|import)\s*\(?\s*['"]([^'"]+)['"]|import\(\s*['"]([^'"]+)['"]\s*\)|require\(\s*['"]([^'"]+)['"]\s*\)''')
def unit(path):
    p=os.path.relpath(path,R).split(os.sep)
    if p[0]=='packages': return 'pkg:'+p[1]
    if p[:2]==['src','lib']: return 'lib:'+(p[2].split('.')[0] if len(p)>3 else p[2].rsplit('.',1)[0])
    if p[:2]==['src','app']:
        if len(p)>3 and p[2]=='api': return 'api:'+p[3]
        return 'app:'+(p[2] if len(p)>3 else 'root')
    if p[0]=='src': return 'src:'+p[1].rsplit('.',1)[0]
    return None
def resolve(src, spec):
    if spec.startswith('@/'): t=os.path.join(R,'src',spec[2:])
    elif spec.startswith('.'): t=os.path.normpath(os.path.join(os.path.dirname(src),spec))
    elif spec.startswith('@bi/'): return 'pkg:'+spec.split('/')[1]
    else: return None
    return unit(t+'.ts')
files=collections.Counter(); E=collections.Counter()
for base in ('src','packages'):
    for d,dirs,fs in os.walk(os.path.join(R,base)):
        dirs[:]=[x for x in dirs if x not in('node_modules','__tests__','dist','.next')]
        for f in fs:
            if not f.endswith(('.ts','.tsx','.mts')) or '.test.' in f or '.spec.' in f: continue
            p=os.path.join(d,f); u=unit(p)
            if not u: continue
            files[u]+=1
            for m in IMP.finditer(open(p,errors='ignore').read()):
                t=resolve(p,next(g for g in m.groups() if g))
                if t and t!=u: E[(u,t)]+=1
json.dump({'files':files,'edges':{f'{a}|{b}':n for (a,b),n in E.items()}},open(sys.argv[1],'w'))
print(len(files),'units',sum(files.values()),'files',len(E),'edges')
