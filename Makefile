.PHONY: all setup test native package
all: test

# Compile only against the observer's ABI declarations. No game headers needed.
LLVM ?= 19
MIPS = -target mips -mips2 -mabi=32 -O2 -G0 -mno-abicalls -mno-odd-spreg \
       -mno-check-zero-division -fomit-frame-pointer -ffast-math \
       -fno-unsafe-math-optimizations -fno-builtin-memset -ffunction-sections \
       -nostdinc -DNDEBUG -Wall -Wextra -Werror -Wno-unsupported-floating-point-opt

setup:
	python3 -B tools/setup.py

build:
	mkdir -p build

test: | build
	python3 -B -m tools.results

native: | build
	$(CC) -std=c11 -Wall -Wextra -Werror -pedantic -O2 tests/observer.c -o build/test_observer
	build/test_observer

package: | build
	clang-$(LLVM) $(MIPS) -c src/observer.c -o build/observer.o
	ld.lld-$(LLVM) -nostdlib -e 0 -T mod.ld --unresolved-symbols=ignore-all --emit-relocs build/observer.o -o build/mod.elf
	python3 -B -m tools.verify
