# RISC-V Assembler and Simulator

A Python-based assembler and instruction-level simulator for a subset of the RISC-V ISA.
The assembler converts RISC-V assembly code into 32-bit binary machine instructions,
which are then executed by a simulator that models register and memory behavior.

This project demonstrates low-level understanding of instruction encoding,
CPU execution flow, and system-level programming concepts.

---

## Features

- Supports RISC-V R, I, S, B, and J instruction formats
- Label resolution using a symbol table
- Instruction encoding into 32-bit binary format
- Instruction-level simulation with program counter tracking
- Register file and memory state tracing
- Generates execution trace and memory dump

---

## Project Structure
```

riscv-assembler-simulator/
├── assembler.py
├── simulator.py
├── README.md
├── .gitignore
├── examples/
│ ├── input.asm
│ ├── output.bin
│ └── trace.txt
└── docs/
└── design.md

```
---

## Instruction Set Supported

### R-Type
- add, sub, and, or, xor
- slt, srl

### I-Type
- addi, lw, jalr

### S-Type
- sw

### B-Type
- beq, bne, blt, bge

### J-Type
- jal

---

## How to Run

### Step 1: Assemble
Convert assembly code into binary machine code.


### Step 2: Simulate
Execute the binary instructions and generate execution trace.


---

## Output

- `output.bin` contains 32-bit binary encoded instructions
- `trace.txt` contains:
  - Program counter values
  - Register file state after each instruction
  - Final memory dump

---

## Notes

- Register `x0` is hardwired to zero
- Program halts when a branch instruction with zero offset is encountered
- Memory addresses start from `0x00010000`

---

## Author

Faizan Chaudhry  
Indraprastha Institute of Information Technology Delhi, IIITD

