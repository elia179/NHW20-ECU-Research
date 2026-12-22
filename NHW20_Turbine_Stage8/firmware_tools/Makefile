CC ?= cc
CFLAGS ?= -O2
.PHONY: clean
libv850.so: wrapper.c v850-dis.c v850-opc.c
	$(CC) $(CFLAGS) -fPIC -shared -I. wrapper.c v850-dis.c v850-opc.c -o $@
clean:
	rm -f libv850.so
