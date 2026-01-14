# Design and Architecture

## Overview

This project consists of two major components:
1. An assembler that translates RISC-V assembly instructions into binary machine code
2. A simulator that executes the binary instructions and models CPU behavior

The design follows a clear separation between instruction encoding and execution.

---

## Assembler Design

### Parsing
- Input assembly code is processed line by line
- Comments are removed using regular expressions
- Labels are detected and stored in a symbol table

### Symbol Table
- Maps labels to instruction addresses
- Enables branch and jump target resolution

### Instruction Encoding
Each instruction format is encoded according to the RISC-V specification:
- R-Type: funct7 | rs2 | rs1 | funct3 | rd | opcode
- I-Type: imm | rs1 | funct3 | rd | opcode
- S-Type: imm[11:5] | rs2 | rs1 | funct3 | imm[4:0] | opcode
- B-Type and J-Type use split immediate fields

---

## Simulator Design

### Instruction Fetch
- Instructions are fetched using the program counter
- Program counter increments by 4 unless modified by control flow

### Decode and Execute
- Opcode determines instruction type
- Helper functions parse instruction fields
- Execution updates registers and memory

### Register File
- 32 general-purpose registers
- Register x0 is hardwired to zero

### Memory Model
- Word-addressable memory
- Address range starts from 0x00010000

---

## Halting Condition

The simulator halts execution when a branch instruction with zero offset is encountered.
This provides a simple and explicit termination mechanism.

---

## Design Rationale

- Emphasis on clarity over optimization
- Instruction-level simulation for educational transparency
- Modular structure for easy extension

---

## Possible Extensions

- Support for additional RISC-V instructions
- Pipelined execution simulation
- ELF file input support
- Improved memory abstraction

