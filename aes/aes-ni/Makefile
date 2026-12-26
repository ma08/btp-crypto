CXX      ?= g++
CXXFLAGS ?= -O3 -maes -msse4 -w

test_aesni: main.c aes_intrinsic.c
	$(CXX) $(CXXFLAGS) -o $@ $^

test: test_aesni
	./test_aesni

clean:
	rm -f test_aesni

.PHONY: test clean
