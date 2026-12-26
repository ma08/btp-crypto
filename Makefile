# Top-level build. `make` builds everything; `make demo` runs the toy attacks (seconds).
# The full AES attacks build anywhere with AES-NI but need ~100-130 GB of RAM to run.
SUBDIRS := mini-aes/nibble mini-aes/byte aes/aes-ni aes/attack

all:
	@for d in $(SUBDIRS); do $(MAKE) -s -C $$d || exit 1; done

demo: all
	@echo "== AES-NI self-test (AES-256 FIPS vector) =="; $(MAKE) -s -C aes/aes-ni test
	@echo; echo "== Mini-AES, 4-bit cells: 5-round impossible differential attack =="; cd mini-aes/nibble && ./idAttack
	@echo; echo "== Mini-AES, 8-bit cells: 5-round impossible differential attack (~30 s) =="; cd mini-aes/byte && ./idAttack 27

clean:
	@for d in $(SUBDIRS); do $(MAKE) -s -C $$d clean; done

.PHONY: all demo clean
