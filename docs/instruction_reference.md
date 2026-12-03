# Supported instruction reference

All instructions are 32 bits wide. `x0` reads as zero and discards writes. Arithmetic, effective addresses and PC updates use 32-bit wraparound. `pc` in the table is the address of the current instruction.

| Mnemonic | Operands | Operation |
|---|---|---|
| add | rd, rs1, rs2 | Add registers |
| sub | rd, rs1, rs2 | Subtract rs2 from rs1 |
| and | rd, rs1, rs2 | Bitwise AND |
| or | rd, rs1, rs2 | Bitwise OR |
| xor | rd, rs1, rs2 | Bitwise XOR |
| slt | rd, rs1, rs2 | Write 1 when rs1 is signed less than rs2, otherwise 0 |
| srl | rd, rs1, rs2 | Shift right with zero fill by the low five bits of rs2 |
| addi | rd, rs1, imm | Add a signed immediate |
| lw | rd, imm(rs1) | Read the aligned word at rs1 + imm |
| sw | rs2, imm(rs1) | Write rs2 to the aligned word at rs1 + imm |
| beq | rs1, rs2, offset | Branch if equal |
| bne | rs1, rs2, offset | Branch if unequal |
| blt | rs1, rs2, offset | Branch if signed rs1 < rs2 |
| bge | rs1, rs2, offset | Branch if signed rs1 ≥ rs2 |
| bltu | rs1, rs2, offset | Branch if unsigned rs1 < rs2 |
| bgeu | rs1, rs2, offset | Branch if unsigned rs1 ≥ rs2 |
| jal | rd, offset | Write pc + 4 to rd and jump to pc + offset |
| jalr | rd, rs1, imm | Write pc + 4 to rd and jump to (rs1 + imm) with bit zero cleared |

I- and S-type immediates range from −2048 through 2047. B-type byte offsets range from −4096 through 4094 in steps of two. J-type byte offsets range from −1048576 through 1048574 in steps of two. An even offset is encodable. When the simulator takes a branch or jump, its target must be aligned to four bytes. A not-taken branch advances four bytes.

The [official RV32I ISA specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html) provides instruction formats and semantics. The default halt rule and sparse word memory are simulator conventions.
