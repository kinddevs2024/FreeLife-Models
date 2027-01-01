import json,subprocess as sp,concurrent.futures as cf,hashlib,sys,pathlib
i=int(sys.argv[1]);tag='glb-'+str(i)
rows=[x for x in json.load(open('incoming46.json')) if x['round']==i]
assert 36<=i<=46 and len(rows)==100
def run(*a):return sp.check_output(a)
if sp.call(['gh','release','view',tag],stdout=sp.DEVNULL):run('gh','release','create',tag,'--latest=false','--notes','FreeLife models. Attribution, license and source in incoming46.json and embedded in each GLB.')
def assets():return {x['name']:x['digest'] for x in json.loads(run('gh','release','view',tag,'--json','assets'))['assets']}
done=assets()
def process(x):
 p=pathlib.Path(x['id']+'.glb')
 if p.name in done:
  assert done[p.name]=='sha256:'+x['sha256']
  return
 assert x['origin'].startswith('https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/')
 run('curl','-fsSL','--retry','4','--max-time','150',x['origin'],'-o',str(p))
 assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
 run('gh','release','upload',tag,str(p))
 p.unlink()
with cf.ThreadPoolExecutor(4) as e:list(e.map(process,rows))
assert assets()=={x['id']+'.glb':'sha256:'+x['sha256'] for x in rows}
