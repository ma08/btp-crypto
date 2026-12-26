# 5-round AES impossible differential attacks (ATIS 2017).
# Requires an x86-64 CPU with AES-NI. See README.md for memory/time requirements.
CXX      ?= g++
CXXFLAGS ?= -O3 -maes -msse4 -w
AESNI    := ../aes-ni/aes_intrinsic.c
COMMON   := $(AESNI) aes.c attack_helper.c

BINS := precompute_hashtable merge_hashtable attack_aes128_5r attack_aes256_5r_k1 attack_aes256_6r_k1

all: $(BINS)

precompute_hashtable: precompute_hashtable.c aes.c
	$(CXX) $(CXXFLAGS) -o $@ $^

merge_hashtable: merge_hashtable.c
	$(CC) -O3 -w -o $@ $^

attack_%: attack_%.c $(COMMON) attack_helper.h
	$(CXX) $(CXXFLAGS) -o $@ $< $(COMMON)

clean:
	rm -f $(BINS)

.PHONY: all clean
