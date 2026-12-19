"""Prepare a separate cache from local git object stores. Does not execute their code."""
import argparse,subprocess,hashlib
from pathlib import Path
from core import check,require
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('repositories',type=Path,help='parent of owner/repository checkouts')
p.add_argument('destination',type=Path,help='new cache')
a=p.parse_args()
pins=check()
jobs=[(x,x,'sources/'+x['local']) for x in pins['external_files']]
for key in ['wexp_ref','wexp_check']:
    jobs.extend((pins[key],m,key+'/'+m['path']) for m in pins[key]['modules'])
a.destination.mkdir()
for repo,m,dest in jobs:
    git=a.repositories/repo['repository']
    b=subprocess.check_output(['git','-C',str(git),'cat-file','blob',repo['commit']+':'+m['path']])
    require(hashlib.sha256(b).hexdigest()==m['sha256'],dest)
    f=a.destination/dest
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_bytes(b)
print(len(jobs),'files pinned')
