import json,struct,urllib.request as u,concurrent.futures as cf,time
def scan(x):
 for j in range(3):
  try:
   with u.urlopen(x['glb'],timeout=30) as f:
    n=struct.unpack('<4s4I',f.read(20))[3]
    d=json.loads(f.read(n))
   imgs=d.get('images',[])
   mats=d.get('materials',[])
   prim=[p for m in d['meshes'] for p in m['primitives']]
   return dict(id=x['id'],name=x['name'],im=[i.get('mimeType',i.get('uri','')[:50]) for i in imgs],tx=d.get('textures',[]),mat=mats,attr=list(set(','.join(sorted(p['attributes'])) for p in prim)),used=list(set(p.get('material',-1) for p in prim)),ext=d.get('extensionsUsed',[]),images=[i.get('name','') for i in imgs])
  except Exception as e:
   if j==2:return dict(id=x['id'],error=str(e))
   time.sleep(1)
with cf.ThreadPoolExecutor(10) as pool:
 json.dump(list(pool.map(scan,[x for x in json.load(open('catalog.json')) if x.get('glb')])),open('audit.json','w'))
