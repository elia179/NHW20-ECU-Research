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
REFERENCE_HASHES = {
 'a376c2751ce83e4030b2a57a62d5797859eb04bf8ac1257a08763215da826d37': '47051',
 '35277a824b5c314c1f2c50642ec77b4f0a8e63c00ccefca4e5f5950d7c36c871': '47052',
}

def reference_id(img):
 digest=hashlib.sha256(img.data).hexdigest()
 if digest not in REFERENCE_HASHES:
  raise ValueError('Dispatch resolution requires a verified reference image')
 return REFERENCE_HASHES[digest]

def verified_phase_targets(img):
 """Resolve only the eight-phase dispatch proven in the two ECM references."""
 reference_id(img)
 if u16(img.data,0xd04)!=7 or u32(img.data,0x91c)!=0x10b80:
  raise ValueError('Unexpected phase mask or task pointer')
 result={}
 for call,base in ((0x1096e,0xda4),(0x10984,0xe78),(0x1099a,0x14dc),(0x109b0,0x1a50)):
  targets=[u32(img.data,base+4*phase) for phase in range(8)]
  if any(t<0xd000 or t>=len(img.data) or t%2 for t in targets):
   raise ValueError('Invalid phase dispatch target')
  result[call]=targets
 return result

def verified_switch_targets(img, include_interrupt_switches=False):
 """Resolve the manually established unsigned bounds for the reference switches."""
 ident=reference_id(img)
 counts={0x168c2:7,0x1d386:8,0x20562:8,0x1d9d4:8}
 counts.update({0x36cfe:8,0x66548:11,0x36958:8,0x36ada:8} if ident=='47051'
               else {0x36cec:8,0x664b8:11,0x36946:8,0x36ac8:8})
 if include_interrupt_switches:
  counts.update({0x151aa:11,0x68c3c:25,0x691f2:10,0x69c20:8} if ident=='47051' else {0x151aa:11,0x68bac:25,0x69162:10,0x69b90:8})
 result={}
 for site,count in counts.items():
  length,instruction=img.at(site)
  if length!=2 or not instruction.startswith('switch'):
   raise ValueError(f'Unexpected switch at {site:#x}')
  table=site+2
  targets=[table+2*struct.unpack_from('<h',img.data,table+2*i)[0] for i in range(count)]
  if any(t < table+2*count or t >= len(img.data) or t%2 or img.at(t)[1].startswith('.') for t in targets):
   raise ValueError(f'Invalid switch target at {site:#x}')
  result[site]=targets
 return result

def verified_interrupt_targets(img):
 """Map external exception vectors through the observed ECR-indexed ROM table."""
 reference_id(img)
 result={}
 for vector in range(0x80,0x760,0x10):
  target=u32(img.data,0x9a8+4*(vector>>4))
  if target<0xd000 or target>=len(img.data) or target%2:
   raise ValueError(f'Invalid interrupt handler at vector {vector:#x}')
  result[vector]=target
 return result

def build(img, resolve_indirect_returns=False, resolve_phase_dispatch=False, resolve_bounded_switches=False, resolve_interrupts=False):
 b=img.data; n=len(b)
 resolve_bounded_switches=resolve_bounded_switches or resolve_interrupts
 resolve_phase_dispatch=resolve_phase_dispatch or resolve_bounded_switches
 phase_targets=verified_phase_targets(img) if resolve_phase_dispatch else {}
 switch_targets=verified_switch_targets(img,resolve_interrupts) if resolve_bounded_switches else {}
 resolve_indirect_returns=resolve_indirect_returns or resolve_phase_dispatch
 interrupt_targets=verified_interrupt_targets(img) if resolve_interrupts else {}
 seeds=set(interrupt_targets.values())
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
   elif op=='switch' and p in switch_targets:
    branch_edges[p]=switch_targets[p]
    for target in sorted(set(switch_targets[p])):
     owner.setdefault(target,f);q.append(target)
    break
   elif op in ('jmp','reti','feret','eiret','ctret','halt','switch') or (op=='dispose' and re.search(r'\},',s)):
    break
   if nextp>=n or nextp%2:break
   previous=(p,l,s)
   p=nextp
 return {'vectors':vectors,'nodes':nodes,'owners':owner,'calls':calls,'functions':sorted(funcs),'branches':branch_edges,'indirect_calls':indirect_calls,'phase_dispatch_targets':phase_targets,'bounded_switch_targets':switch_targets,'interrupt_targets':interrupt_targets}
if __name__=="__main__":
 import argparse
 parser=argparse.ArgumentParser(description="ECM partial V850 control-flow analysis")
 parser.add_argument("image", type=Path)
 parser.add_argument("output", type=Path)
 parser.add_argument("--resolve-indirect-returns", action="store_true")
 parser.add_argument("--resolve-phase-dispatch", action="store_true", help="Resolve verified eight-phase reference tables")
 parser.add_argument("--resolve-bounded-switches", action="store_true", help="Resolve verified reference switch bounds and phase tables")
 parser.add_argument("--resolve-interrupts", action="store_true", help="Include verified ECR-indexed interrupt callbacks")
 args=parser.parse_args()
 img=Image(args.image);out=build(img,args.resolve_indirect_returns,args.resolve_phase_dispatch,args.resolve_bounded_switches,args.resolve_interrupts);args.output.write_text(json.dumps(out))
 print('function entry candidates',len(out['functions']),'decoded instructions',len(out['nodes']),'bytes',sum(v[0] for v in out['nodes'].values()),'direct call sites',len(out['calls']))
 print('switch instructions',sum(s.startswith('switch') for l,s in out['nodes'].values()))

 print('explicit indirect-call continuations',len(out['indirect_calls']))
 print('resolved phase dispatch sites',len(out['phase_dispatch_targets']))
 print('resolved bounded switch sites',len(out['bounded_switch_targets']))
 print('interrupt callback table entries',len(out['interrupt_targets']))

