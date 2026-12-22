#include "sysdep.h"
#include <stdarg.h>
#include "disassemble.h"
typedef struct {const unsigned char *data; unsigned size; char *out; int cap, n;} ctx;
static int readmem(bfd_vma addr,bfd_byte *dest,unsigned len,struct disassemble_info *i){
 ctx *c=i->stream; if(addr>c->size||len>c->size-addr)return 1;
 memcpy(dest,c->data+addr,len);return 0;
}
static void memerr(int s,bfd_vma a,struct disassemble_info *i){(void)s;(void)a;(void)i;}
static int output(void *v,const char *fmt,...){
 ctx *c=v; va_list ap; va_start(ap,fmt); int n=vsnprintf(c->out+c->n,c->cap-c->n,fmt,ap); va_end(ap);
 if(n>0)c->n+=(n<c->cap-c->n?n:c->cap-c->n-1); return n;
}
static void addr(bfd_vma a,struct disassemble_info *i){output(i->stream,"0x%08x",(unsigned)a);}
int decode(const unsigned char *data,unsigned size,unsigned pc,unsigned mach,char *out,int cap){
 ctx c={data,size,out,cap,0};out[0]=0;
 struct disassemble_info i={mach,&c,output,readmem,memerr,addr};
 return print_insn_v850(pc,&i);
}
