CC     ?= gcc
CFLAGS ?= -O2 -w

all: idAttack analysis xorAll

%: %.c miniAES.c miniAES.h
	$(CC) $(CFLAGS) -o $@ $< miniAES.c

clean:
	rm -f idAttack analysis xorAll

.PHONY: all clean
