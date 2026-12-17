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
<<<<<<< HEAD

## RVision extensions

The tables above describe the original course subset. RVision additionally accepts:

| Instructions | Operands and behavior |
|---|---|
| `sll sra sltu` | `rd, rs1, rs2`. Shift by the lower five bits of rs2 or compare as unsigned. |
| `slli srli srai` | `rd, rs1, shamt`. Immediate shift amount 0–31. |
| `andi ori xori slti sltiu` | `rd, rs1, imm`. Sign-extend the 12-bit immediate before the operation. sltiu compares the resulting bit pattern as unsigned. |
| `lb lbu lh lhu` | `rd, offset(rs1)`. Load one or two bytes. lb and lh sign-extend the result. |
| `sb sh` | `rs2, offset(rs1)`. Store the low byte or halfword. |
| `lui auipc` | `rd, imm20`. Place the immediate in bits 31:12. auipc also adds the current PC. |
| `li mv nop j ret` | Assembler aliases. li chooses one or two instructions based on its literal; the remaining aliases use one. |

Numeric literals can use decimal, `0x` hexadecimal, or `0b` binary forms. `jalr rd, offset(rs1)` is also accepted. Instructions use four-byte alignment at execution, even though the B and J encodings represent offsets in two-byte units.
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
