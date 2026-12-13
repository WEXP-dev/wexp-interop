"""Check each tracked file as bytes and as a Git mode, independently of the index."""
import hashlib, json, os, stat, subprocess, sys
def git(*args): return subprocess.check_output(['git', *args])
commit = git("rev-parse","HEAD").decode().strip()
tree = git("rev-parse","HEAD^{tree}").decode().strip()
if [commit,tree] != sys.argv[1:3]: raise ValueError([commit,tree])
rows = git("ls-tree","-r","-z","HEAD").split(b'\0')[:-1]
execs=[]
for row in rows:
    header, name = row.split(b'\t',1)
    mode,kind,oid = header.split()
    filemode = os.lstat(name).st_mode
    if not stat.S_ISREG(filemode) or kind!=b'blob': raise ValueError(name)
    actual = b'100755' if filemode & 0o111 else b'100644'
    if mode != actual: raise ValueError(name)
    if mode == b'100755': execs.append(name.decode())
    with open(name,'rb') as f: data=f.read()
    if hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest().encode()!=oid: raise ValueError(name)
if len(rows)!=1545 or len(execs)!=3: raise ValueError('count')
print(json.dumps(dict(commit=commit,tree=tree,files=len(rows),executables=execs,ls_tree_z_sha256=hashlib.sha256(b'\0'.join(rows)+b'\0').hexdigest())))
