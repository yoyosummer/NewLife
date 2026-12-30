from pathlib import Path
import subprocess,time,sys
base=Path('renders/qingxi')
seen=set()
start=time.time()
while len(seen)<12 and time.time()-start<2400:
 for f in sorted(base.glob('*.ok')):
  s=f.stem
  if s in seen:continue
  seen.add(s)
  with (base/(s+'.full.log')).open('w') as log:
   r=subprocess.run([sys.executable,str(base/'run.py'),s],stdout=log,stderr=subprocess.STDOUT)
  print(s,r.returncode,flush=True)
 time.sleep(1)
