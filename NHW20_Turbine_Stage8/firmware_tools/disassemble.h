#include "bfd.h"
struct disassemble_info {
  unsigned long mach;
  void *stream;
  int (*fprintf_func)(void *,const char *,...);
  int (*read_memory_func)(bfd_vma,bfd_byte *,unsigned int,struct disassemble_info *);
  void (*memory_error_func)(int,bfd_vma,struct disassemble_info *);
  void (*print_address_func)(bfd_vma,struct disassemble_info *);
};
int print_insn_v850(bfd_vma,struct disassemble_info *);
