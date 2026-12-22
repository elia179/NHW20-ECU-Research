from v850_decoder import Image
import re, json, collections, sys
from pathlib import Path
import struct
import hashlib
# User binary is read-only. Decoder output is analysis only.
def u16(b,p): return int.from_bytes(b[p:p+2],"little")
def u32(b,p): return int.from_bytes(b[p:p+4],"little")
def branch_operand(s):
 m=re.search(r"0x([0-9a-f]+)",s)
 return int(m[1],16) if m else None
def verified_phase_targets(img):
 """Resolve only the eight-phase dispatch proven in the two ECM references."""
 digest=hashlib.sha256(img.data).hexdigest()
 if digest not in {
  'a376c2751ce83e4030b2a57a62d5797859eb04bf8ac1257a08763215da826d37',
  '35277a824b5c314c1f2c50642ec77b4f0a8e63c00ccefca4e5f5950d7c36c871',
 }:
  raise ValueError('Phase dispatch resolution requires a verified reference image')
 if u16(img.data,0xd04)!=7 or u32(img.data,0x91c)!=0x10b80:
  raise ValueError('Unexpected phase mask or task pointer')
 result={}
 for call,base in ((0x1096e,0xda4),(0x10984,0xe78),(0x1099a,0x14dc),(0x109b0,0x1a50)):
  targets=[u32(img.data,base+4*phase) for phase in range(8)]
  if any(t<0xd000 or t>=len(img.data) or t%2 for t in targets):
   raise ValueError('Invalid phase dispatch target')
  result[call]=targets
 return result

def build(img, resolve_indirect_returns=False, resolve_phase_dispatch=False):
 b=img.data; n=len(b)
 phase_targets=verified_phase_targets(img) if resolve_phase_dispatch else {}
 resolve_indirect_returns=resolve_indirect_returns or resolve_phase_dispatch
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
 q=collections.deque(sorted(seeds));nodes={};owner={};calls=collections.defaultdict(list);branch_edges={};indirect_calls={};funcs=set(seeds)
 # direct calls are function starts; conditional branches retain owner
 while q:
  start=q.popleft()
  if not (0<=start<n and not start%2) or start in nodes:continue
  p=start; f=owner.get(start,start)
  previous=None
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
   elif op == 'jmp' and resolve_indirect_returns and previous is not None:
    # V850 compiler-generated indirect call: load the immediate return PC
    # into lp, then jump via a different register. The callee is unresolved,
    # but the explicit continuation is an evidence-backed CFG edge.
    prev_pc, prev_len, prev_ins = previous
    match = re.fullmatch(r"mov\s+0x([0-9a-f]+), lp", prev_ins)
    if (match and prev_pc + prev_len == p and int(match[1], 16) == nextp
            and re.fullmatch(r"jmp\s+\[r(?:[1-9]|[12][0-9]|30)\]", s)):
     indirect_calls[p] = nextp
     branch_edges[p] = [nextp]
     if p in phase_targets:
      for target in sorted(set(phase_targets[p])):
       funcs.add(target);owner.setdefault(target,target);q.append(target)
    else:
     break
   elif op in ('jmp','reti','feret','eiret','ctret','halt','switch') or (op=='dispose' and re.search(r'\},',s)):
    break
   if nextp>=n or nextp%2:break
   previous=(p,l,s)
   p=nextp
 return {'vectors':vectors,'nodes':nodes,'owners':owner,'calls':calls,'functions':sorted(funcs),'branches':branch_edges,'indirect_calls':indirect_calls,'phase_dispatch_targets':phase_targets}
if __name__=="__main__":
 import argparse
 parser=argparse.ArgumentParser(description="ECM partial V850 control-flow analysis")
 parser.add_argument("image", type=Path)
 parser.add_argument("output", type=Path)
 parser.add_argument("--resolve-indirect-returns", action="store_true")
 parser.add_argument("--resolve-phase-dispatch", action="store_true", help="Resolve verified eight-phase reference tables")
 args=parser.parse_args()
 img=Image(args.image);out=build(img,args.resolve_indirect_returns,args.resolve_phase_dispatch);args.output.write_text(json.dumps(out))
 print('function entry candidates',len(out['functions']),'decoded instructions',len(out['nodes']),'bytes',sum(v[0] for v in out['nodes'].values()),'direct call sites',len(out['calls']))
 print('switch instructions',sum(s.startswith('switch') for l,s in out['nodes'].values()))

 print('explicit indirect-call continuations',len(out['indirect_calls']))
 print('resolved phase dispatch sites',len(out['phase_dispatch_targets']))
