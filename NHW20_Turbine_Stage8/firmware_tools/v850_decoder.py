import ctypes, pathlib, sys
lib=ctypes.CDLL(str(pathlib.Path(__file__).with_name("libv850.so").resolve()))
lib.decode.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint,ctypes.c_char_p,ctypes.c_int]
lib.decode.restype=ctypes.c_int
class Image:
 def __init__(self,path):
  self.data=pathlib.Path(path).read_bytes()
  self.ptr=ctypes.create_string_buffer(self.data)
 def at(self,pc):
  if not 0<=pc<len(self.data)-1 or pc%2:return 0,""
  buf=ctypes.create_string_buffer(256)
  n=lib.decode(self.ptr,len(self.data),pc,1,buf,256)
  return n,buf.value.decode("ascii","replace").strip()
 def dump(self,start,end):
  pc=start
  while pc<end:
   n,ins=self.at(pc)
   if n<=0:break
   print(f"{pc:06x}  {self.data[pc:pc+n].hex(' '):23s}  {ins}")
   pc+=n
if __name__=="__main__":
 i=Image(sys.argv[1]);i.dump(int(sys.argv[2],16),int(sys.argv[3],16))
