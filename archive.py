import gzip,json,subprocess as sp,struct,os,concurrent.futures as cf
def get(url,path):
 sp.run(['curl','--retry','2','--max-time','180','-fsSL',url,'-o',path],check=True)
base='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
get(base+'object-paths.json.gz','paths.gz')
paths=json.load(gzip.open('paths.gz'))
items=[x for x in json.load(open('catalog.json')) if not x.get('glb') and x['license'].startswith('CC') and x['id'] in paths]
print('Available',len(items),flush=True)
def archive(x):
 i=x['id'];p=i+'.glb'
 try:
  get(base+paths[i],p)
  with open(p,'rb') as f:
   magic,v,size,n,t=struct.unpack('<4s4I',f.read(20))
   assert magic==b'glTF' and size==os.stat(p).st_size and v==2
   info=json.loads(f.read(n))['asset']['extras']
   assert i in info['source'] and info['license'].split()[0] in ['CC-BY-4.0','CC0-1.0','CC0']
  return p
 except Exception as e:print(i,e,flush=True)
for k in range(0,len(items),50):
 tag='glb-'+str(int(os.environ['GITHUB_RUN_ID'])*100+k//50)
 if sp.run(['gh','release','view',tag],stdout=sp.DEVNULL).returncode:sp.run(['gh','release','create',tag,'--notes','Objaverse GLB · Original attribution and licenses in catalog.json and embedded in each file.'],check=True)
 with cf.ThreadPoolExecutor(4) as pool: files=list(filter(None,pool.map(archive,items[k:k+50])))
 if files:sp.run(['gh','release','upload',tag,'--clobber',*files],check=True)
 for p in files:os.remove(p)
