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
def verified_exception_return(img):
 import hashlib
 offsets={
  'f8b334f55ce6c5949ce22eb50ff1dc86ba61746c83fc4780c0716de5388119f6':0x54fe8,
  '3feeb3916703dd7254192a3668c16a7b4835081cba52a8afa5aaf504a78cae06':0x55140,
  'fc402104fe0c7d8eaf17a7690fe35bea17ec753142f2ec73b62c43a16725ea20':0x583e6,
  'cf973c9caf1bbdb13a04fd9f6235e3d807af0c33e1d48f69f78c596e94512017':0x556d0,
 }
 target=offsets.get(hashlib.sha256(img.data).hexdigest())
 if target is None:
  raise ValueError('Exception return recognition requires a verified reference image')
 if img.at(target+0x3e)[1]!='ld.h\t0[lp], lp' or img.at(target+0x4a)[1]!='reti':
  raise ValueError('Exception return helper does not match expected layout')
 return target

def verified_switch_targets(img, exception_return):
 common={0xd756:8,0xc7e0:8,0xe57a:11,0xcd36:8}
 if exception_return==0x583e6:
  common={a+0x1000:c for a,c in common.items()}
  common.update({0x19650:7,0x19766:7,0x1574a:12,0x1e3ce:8,0x190f8:11,0x1dd36:7,0x1de44:7,0x1d540:10})
 elif exception_return==0x556d0:
  common.update({0x185f4:7,0x1870a:7,0x1470e:12,0x1d35a:8,0x1809c:11,0x1ccc2:7,0x1cdd0:7,0x1c4cc:10})
 else:
  common.update({0x19760:7,0x19876:7,0x15886:12,0x1e10a:8,0x19208:11,0x1da72:7,0x1db80:7,0x1d276:10})
 result={}
 for site,count in common.items():
  length,instruction=img.at(site)
  if length!=2 or not instruction.startswith('switch'):
   raise ValueError(f'Unexpected switch at {site:#x}')
  table=site+2
  targets=[table+2*struct.unpack_from('<h',img.data,table+2*i)[0] for i in range(count)]
  if any(t < table+2*count or t >= len(img.data) or t%2 or img.at(t)[1].startswith('.') for t in targets):
   raise ValueError(f'Invalid switch target at {site:#x}')
  result[site]=targets
 return result

def build(img, recognize_exception_returns=False, resolve_bounded_switches=False):
 b=img.data; n=len(b)
 exception_return=verified_exception_return(img) if recognize_exception_returns or resolve_bounded_switches else None
 switch_targets=verified_switch_targets(img,exception_return) if resolve_bounded_switches else {}
 exception_metadata={}
 seeds=set()
 vectors={}
 # NHW20 images have vectors through 0x750 inclusive. Require padding
 # to distinguish vector slots from following identification/table data.
 for p in range(0,0x760,16):
  if b[p+4:p+16] != b'\xff'*12:continue
  l,s=img.at(p)
  if s.startswith('jr\t'):
   t=branch_operand(s)
   if t is not None and 0<=t<n:
    seeds.add(t);vectors[p]=t
 # The reset path contains known reti continuations and a direct main call.
 if 0 not in vectors: raise ValueError("No matching V850 reset vector; unsupported image layout")
 reset=vectors[0]
 for p in range(reset,reset+0x200,2):
  l,s=img.at(p)
  m=re.fullmatch(r"mov\s+0x([0-9a-f]+), r10",s)
  if m:
   t=int(m[1],16)
   if p<t<=p+0x20:seeds.add(t)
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
     if t==exception_return:
      exception_metadata[nextp]=u16(b,nextp)
      break
   elif op=='jr':
    if t is not None and t!=p and 0<=t<n:
     owner.setdefault(t,f);q.append(t);branch_edges[p]=[t]
    break
   elif op.startswith('b') and op not in ('bsw','bsh','bcond','bins','bset'):
    if t is not None and 0<=t<n:
     owner.setdefault(t,f);q.append(t);branch_edges[p]=[t]
    if op=='br':break
   elif op=='switch' and p in switch_targets:
    branch_edges[p]=switch_targets[p]
    for target in sorted(set(switch_targets[p])):
     owner.setdefault(target,f);q.append(target)
    break
   elif op in ('jmp','reti','feret','eiret','ctret','halt','switch') or (op=='dispose' and re.search(r'\},',s)):
    break
   if nextp>=n or nextp%2:break
   p=nextp
 return {'vectors':vectors,'nodes':nodes,'owners':owner,'calls':calls,'functions':sorted(funcs),'branches':branch_edges,'exception_return_metadata':exception_metadata,'bounded_switch_targets':switch_targets}
if __name__=="__main__":
 import argparse
 parser=argparse.ArgumentParser(description="HV partial V850 CFG")
 parser.add_argument("image", type=Path)
 parser.add_argument("output", type=Path)
 parser.add_argument("--recognize-exception-returns", action="store_true")
 parser.add_argument("--resolve-bounded-switches", action="store_true")
 args=parser.parse_args()
 img=Image(args.image);out=build(img,args.recognize_exception_returns,args.resolve_bounded_switches);args.output.write_text(json.dumps(out))
 print('function entry candidates',len(out['functions']),'decoded instructions',len(out['nodes']),'bytes',sum(v[0] for v in out['nodes'].values()),'direct call sites',len(out['calls']))
 print('switch instructions',sum(s.startswith('switch') for l,s in out['nodes'].values()))

 print("exception return metadata sites",len(out["exception_return_metadata"]))
