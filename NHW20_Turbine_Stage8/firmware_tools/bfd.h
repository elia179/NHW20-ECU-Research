#include <stdint.h>
typedef uint64_t bfd_vma; typedef unsigned char bfd_byte;
static inline uint16_t bfd_getl16(const bfd_byte *p) {return (uint16_t)p[0] | (uint16_t)p[1]<<8;}
static inline uint32_t bfd_getl32(const bfd_byte *p) {return (uint32_t)bfd_getl16(p) | (uint32_t)bfd_getl16(p+2)<<16;}
#define bfd_mach_v850e 1
#define bfd_mach_v850e1 2
#define bfd_mach_v850e2 3
#define bfd_mach_v850e2v3 4
#define bfd_mach_v850e3v5 5
enum {
BFD_RELOC_16,
BFD_RELOC_32,
BFD_RELOC_HI16,
BFD_RELOC_LO16,
BFD_RELOC_NONE,
BFD_RELOC_V850_16_PCREL,
BFD_RELOC_V850_16_S1,
BFD_RELOC_V850_16_SPLIT_OFFSET,
BFD_RELOC_V850_17_PCREL,
BFD_RELOC_V850_22_PCREL,
BFD_RELOC_V850_23,
BFD_RELOC_V850_32_ABS,
BFD_RELOC_V850_32_PCREL,
BFD_RELOC_V850_9_PCREL,
BFD_RELOC_V850_CALLT_6_7_OFFSET,
BFD_RELOC_V850_LO16_SPLIT_OFFSET,
BFD_RELOC_V850_TDA_4_4_OFFSET,
BFD_RELOC_V850_TDA_4_5_OFFSET,
BFD_RELOC_V850_TDA_6_8_OFFSET,
BFD_RELOC_V850_TDA_7_7_OFFSET,
BFD_RELOC_V850_TDA_7_8_OFFSET,
};
