from v850_decoder import Image
import re, json, collections, sys
from pathlib import Path
import struct
# User binary is read-only. Decoder output is analysis only.
def u16(b,p): return int.from_bytes(b[p:p+2],"little")
def u32(b,p): return int.from_bytes(b[p:p+4],"little")
def branch_operand(s):
 m=re.search(r"0x([0-9a-f]+)",s)
 return int(m[1],16) if m else None
def build(img):
 b=img.data; n=len(b)
 seeds=set()
 vectors={}
 for p in range(0,0x760,16):
  if b[p+4:p+16] != bytes(12):continue
  l,s=img.at(p)
  if s.startswith('jr\t'):
   t=branch_operand(s)
   if t is not None and 0<=t<n:
    seeds.add(t);vectors[p]=t
 # The reset path contains known reti continuations and a direct main call.
 reset=vectors[0]
 for p in range(reset,reset+0x200,2):
  l,s=img.at(p)
  m=re.fullmatch(r"mov\s+0x([0-9a-f]+), r10",s)
  if m:
   t=int(m[1],16)
   if p<t<=p+0x20:seeds.add(t)
 # RX703200 scheduler reads its task table using base 0x8d8 and task ID*4.
 # Number of tasks at 0x7c9. This seed set is specific to these two images.
 count=b[0x7c9]
 assert count==18
 for pos in range(0x8dc,0x8dc+4*count,4):
  t=u32(b,pos)
  if not (0xd000<=t<n and t%2==0):raise ValueError("unexpected task pointer")
  seeds.add(t)
 q=collections.deque(sorted(seeds));nodes={};owner={};calls=collections.defaultdict(list);branch_edges={};funcs=set(seeds)
 # direct calls are function starts; conditional branches retain owner
 while q:
  start=q.popleft()
  if not (0<=start<n and not start%2) or start in nodes:continue
  p=start; f=owner.get(start,start)
  while (0<=p<n and p not in nodes):
   l,s=img.at(p)
   if l<=0 or s.startswith('.') or not s:break
   nodes[p]=(l,s);owner[p]=f
   op=s.split()[0];t=branch_operand(s);nextp=p+l
   if op=='jarl':
    if t is not None and 0<=t<n:
     calls[p].append(t);funcs.add(t);owner.setdefault(t,t);q.append(t)
   elif op=='jr':
    if t is not None and t!=p and 0<=t<n:
     owner.setdefault(t,f);q.append(t);branch_edges[p]=[t]
    break
   elif op.startswith('b') and op not in ('bsw','bsh','bcond','bins','bset'):
    if t is not None and 0<=t<n:
     owner.setdefault(t,f);q.append(t);branch_edges[p]=[t]
    if op=='br':break
   elif op in ('jmp','reti','feret','eiret','ctret','halt','switch') or (op=='dispose' and re.search(r'\},',s)):
    break
   if nextp>=n or nextp%2:break
   p=nextp
 return {'vectors':vectors,'nodes':nodes,'owners':owner,'calls':calls,'functions':sorted(funcs),'branches':branch_edges}
if __name__=="__main__":
 img=Image(sys.argv[1]);out=build(img); dest=Path(sys.argv[2]);dest.write_text(json.dumps(out))
 print('function entry candidates',len(out['functions']),'decoded instructions',len(out['nodes']),'bytes',sum(v[0] for v in out['nodes'].values()),'direct call sites',len(out['calls']))
 print('switch instructions',sum(s.startswith('switch') for l,s in out['nodes'].values()))
