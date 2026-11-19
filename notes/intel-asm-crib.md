# Intel x86 / x86-64 assembly crib (from the library PDFs)

Our notes, summarized from the library PDFs (which are not in this repo). Page numbers are PDF page indices (the `.pdf` viewer's page), not the printed SDM numbers.

Sources:
- `tiny-guide-to-x86-assembly.pdf` (17 pp): 32-bit basics, registers, addressing, control flow, calling convention.
- `x64_cheatsheet.pdf` (10 pp): x64 registers, operand forms, AT&T suffixes (`movq`, `movzbl`).
- `325462-sdm-vol-1-2abcd-3abcd.pdf` (Intel SDM, 4,834 pp): instruction reference in Volume 2.
- `architecture-instruction-set-extensions-programming-reference.pdf` (214 pp): extensions (AVX, etc.). Not needed for basic RE.

## Registers

- 64-bit: rax rbx rcx rdx rsi rdi rbp rsp, r8–r15. Sub-registers: eax/ax/al (low 32/16/8 bits). Writing a 32-bit register zeroes the upper 32 bits in x86-64. Writing al or ax does not.
- `rsp` = stack pointer, `rbp` = frame pointer by convention. Stack grows down.
- `rip` = instruction pointer. Not writable directly.
- Flags (EFLAGS): ZF (zero), SF (sign), CF (carry), OF (overflow). `cmp` and arithmetic set them; `jcc` reads them.

## Addressing (tiny guide sec. 3.2; cheatsheet sec. 2)

- Effective address: `base + index*scale + disp`, with scale 1, 2, 4 or 8.
- Intel syntax: `[rsi+rcx]`, `[rdi+rcx*4+8]`, `byte [buf]`. The size keyword is needed when the operand size is ambiguous (`mov byte [x], 2`).
- RIP-relative `[rel label]` (NASM `DEFAULT REL`) cannot take an index register. Load the address into a register first (`lea rsi, [buf]`).
- `lea` computes the address and does not read memory (tiny guide sec. 4.1).

## Data movement

- `mov` (no memory-to-memory). SDM Vol 2 PDF p. 177 / 690.
- `movzx r32, byte` zero-extends. SDM Vol 2 PDF p. 480.
- `lea` (PDF p. 1155).
- `push` / `pop` (stack, SDM PDF p. 1705–1707).

## Arithmetic and logic

- `add`, `sub` (PDF p. 605 / 924).
- `inc` (PDF p. 1070).
- `xor` (PDF p. 1712). `xor reg, reg` is the usual way to zero a register.
- `cmp` is `sub` with the result discarded; it only sets flags (PDF p. 751).

## Control flow

- `jmp label` unconditional.
- `jcc` family: `je/jz`, `jne/jnz`, `jl/jg` (signed), `jb/ja` (unsigned), `jle/jge`. Reads flags from the last `cmp`/arithmetic (PDF p. 1111).
- `call` pushes the return address; `ret` pops it into `rip` (PDF p. 1747 for `ret`).
- Loops: `cmp ecx, N` then `jl` (tiny guide sec. 4.3).

## Linux syscalls on x86-64

- `syscall` instruction (PDF p. 1873). Number in `rax`; args in `rdi, rsi, rdx, r10, r8, r9`; return in `rax`.
- Common numbers: `read`=0, `write`=1, `exit`=60.
- A static binary with `_start` does not need libc. Reading it is a good way to see every instruction.

## Calling convention

- System V AMD64: args in `rdi, rsi, rdx, rcx, r8, r9`; return in `rax`; caller-saved: rax rcx rdx rsi rdi r8–r11; callee-saved: rbx rbp r12–r15.
- The 32-bit cdecl convention (tiny guide sec. 6) pushes arguments on the stack and returns in `eax`.

## Reading disassembly (static, on the Mac)

- `objdump -d -M intel <binary>` (AT&T is the default; `-M intel` gives Intel syntax).
- `r2 -A -qc 'pdf @ main' <binary>`.
- `nasm -felf64` plus `ld` builds a static ELF. Use `nasm -l` to see the listing.

## Workflow

1. `file`, `checksec`, `strings`, look for syscall text in the binary.
2. Find `_start`, then follow the `syscall` sites.
3. Trace the input buffer: which `read` fills it, and which instructions touch each byte.
4. Write the transform as a short Python function and check it against a known input.
