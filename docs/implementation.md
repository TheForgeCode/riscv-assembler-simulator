# Implementation study guide

## From source to machine state

An instruction set architecture (ISA) defines the instructions software can issue and their visible effects. RISC-V is an open ISA family. This project uses a subset of RV32I, the 32-bit base integer ISA. A RISC design tends to use simple operations and a load/store model. A CISC ISA can encode more complex work in one instruction. These describe ISA design tendencies. Actual hardware may implement either style with many internal steps.

Assembly expresses an operation with a mnemonic and operands. Machine code stores those choices in a binary word. An opcode identifies a general instruction family. Function fields discriminate operations that share it. A register file is a small numbered set of CPU storage locations. The PC is a byte address for the current instruction. This simulator's state changes are the observable result of fetching, decoding and executing one word.

Binary masks select bits. For example, `(word >> 15) & 31` moves bits 19–15 to the bottom and discards everything else. Left shifts put a field in position. Bitwise OR combines disjoint fields. Python integers are unbounded, so masking with `0xFFFFFFFF` implements modulo 2³². The pattern `0xFFFFFFFF` represents 4294967295 unsigned or −1 signed. For a field of width N, subtract 2ᴺ when its high bit is set. That gives the same signed value as copying the sign into higher bits.

Word alignment means the address is divisible by four. Real RISC-V memory operations address bytes. Little-endian storage places the least significant byte at the lowest address. For example, a little-endian byte representation of `0x007302B3` is `B3 02 73 00`. Here the assembler emits an entire word as text and the data model stores a whole integer per aligned address, so no byte-order conversion occurs.

## Instruction formats and worked fields

Fields are shown from bit 31 toward bit 0. The opcode is seven bits, a register selector is five bits, and `funct3` is three bits. The R-type `funct7` field is seven bits.

| Format | Bits and fields |
|---|---|
| R | 31:25 funct7, 24:20 rs2, 19:15 rs1, 14:12 funct3, 11:7 rd, 6:0 opcode |
| I | 31:20 imm[11:0], 19:15 rs1, 14:12 funct3, 11:7 rd, 6:0 opcode |
| S | 31:25 imm[11:5], 24:20 rs2, 19:15 rs1, 14:12 funct3, 11:7 imm[4:0], 6:0 opcode |
| B | 31 imm[12], 30:25 imm[10:5], 24:20 rs2, 19:15 rs1, 14:12 funct3, 11:8 imm[4:1], 7 imm[11], 6:0 opcode |
| J | 31 imm[20], 30:21 imm[10:1], 20 imm[11], 19:12 imm[19:12], 11:7 rd, 6:0 opcode |

- **R**. For `add x5, x6, x7`, combine `7 << 20`, `6 << 15`, `5 << 7` and `0x33`. The word is `0x007302B3`. Decode its opcode and zero function fields as add, then extract x5, x6 and x7. Checking only funct3 would confuse add and sub.
- **I**. For `addi x5, x6, -1`, the 12-bit immediate is `0xFFF`. Combine `0xFFF << 20`, `6 << 15`, `5 << 7` and `0x13` to get `0xFFF30293`. Decode the immediate by subtracting 4096 from 4095. Treating it as unsigned would add 4095.
- **S**. For `sw x7, -4(x6)`, the 12-bit pattern is `0xFFC`, with high seven bits `0x7F` and low five bits `0x1C`. Pack the high part, x7, x6, funct3=2, the low part and opcode `0x23` to get `0xFE732E23`. Decode by joining `(0x7F << 5) | 0x1C` and sign extending. Bits 11:7 contain immediate bits here.
- **B**. For `beq x6, x7, 8`, the only nonzero immediate slice is imm[4:1]=4, placed at 11:8. Add source fields, funct3=0 and opcode `0x63` to obtain `0x00730463`. Reinsert the implicit zero low bit to recover offset 8. Add 8 to the branch's own PC.
- **J**. For `jal x5, -4`, the 21-bit immediate pattern is `0x1FFFFC`. The encoded slices are 1, `0x3FE`, 1 and `0xFF` in the order shown in the table. Pack x5 and opcode `0x6F` to form `0xFFDFF2EF`. Gather the scattered bits, insert the low zero and sign extend to recover −4. The destination receives PC+4, independently of the target.

The format designers keep register fields in consistent positions and keep the sign bit at bit 31. B and J encode even byte offsets by omitting the invariant low zero. Rotating the remaining bits reduces immediate multiplexing in simple hardware. See the [instruction reference](instruction_reference.md) for the exact ranges and the independent execution alignment rule.

## Two-pass assembly worked example

```asm
start: addi x5, x0, 2
loop:  addi x5, x5, -1
       bne x5, x0, loop
```

Pass one assigns PCs 0, 4 and 8. The symbol table records `start=0` and `loop=4`. Pass two encodes the lines as `0x00200293`, `0xFFF28293` and `0xFE029EE3`. The final displacement is `4 - 8 = -4`. A forward label resolves the same way because all labels are known before pass two begins. Range checks precede masking so a value too wide cannot silently wrap into a valid-looking operand. Source line numbers survive comment removal. A source error leaves an existing output file intact.

| Fetch PC | Operation | x5 after | Resulting PC |
|---|---|---:|---|
| 0x00 | Load initial counter via addi | 2 | 0x04 |
| 0x04 | Decrement | 1 | 0x08 |
| 0x08 | Take the branch | 1 | 0x04 |
| 0x04 | Decrement | 0 | 0x08 |
| 0x08 | Do not take the branch | 0 | 0x0C |

This program completes by linear fall-through. It has three static instructions, five dynamic instructions and three unique PCs. One of two conditional branches is taken.

## Source walkthrough

| File | Entry points and responsibilities |
|---|---|
| `Assembler.py` | `register_to_number` resolves canonical or ABI names. `to_binary` masks and formats a fixed-width field. `assemble_lines` builds the symbol table and encodes collected instructions. `process_line` normalizes the mnemonic and selects an encoder. `encode_r_type` writes register and function fields, `encode_i_type` handles addi/lw/jalr, `encode_s_type` splits the store immediate, and `encode_b_type` and `encode_j_type` resolve relative operands and reorder the bits. `assemble` reads and writes files. |
| `isa.py` | `u32` masks a register or address and `signed` interprets an N-bit field. `decode` extracts fields and checks the opcode/function tuple against the assembler table. The frozen `Instruction` dataclass stores the result with named fields. `Instruction.assembly` restores operand order and spelling. `load_words` validates text input and `listing` presents the decoded word or an unsupported annotation. |
| `Simulator.py` | `Simulator.reset` initializes the session. `loaded` verifies a code address. `check_memory` and `read_memory` enforce alignment and the default-zero model. `step` fetches and decodes, reads operands, computes the result, validates alignment, commits effects and updates statistics. `summary` derives category and memory totals from per-mnemonic counts. `write_trace` streams register rows and writes the fixed memory window at the end. |
| `debugger.py` | Python's `cmd.Cmd` routes the first word of input to matching `do_*` methods. `onecmd` reports bad arguments. `run` checks breakpoint state before delegating to `step`. The command handlers inspect registers, memory and counters, manage breakpoints, or reset the simulator. |
| `main.py` | Builds four argparse subcommands and routes validated arguments to the existing assembler, batch simulator, disassembler or debugger. It catches file/input errors and keeps a Ctrl-C-interrupted debugger inspectable. |
| `tests/test_toolchain.py` | Hand-encoded fixtures anchor assembler and decoder checks. Execution tests verify known state transitions, debugger tests drive commands in memory, and subprocess tests exercise public entry points and example fixtures. |

## Execution, debugging and statistics

The simulator reads the original source register values before it writes a destination. This matters for `jalr x6, x6, 0`, where x6 contributes the target before it receives the link. Arithmetic uses positive stored bit patterns. `slt`, `blt` and `bge` explicitly reinterpret operands as signed. `srl` uses the low five shift bits and shifts the nonnegative pattern right. An aligned store commits a word. A load into x0 still validates and reads memory, then discards the result.

A step maintains one PC. The batch loop emits trace rows as steps complete, while the interactive debugger can inspect the same registers and memory after each step. The decoder has no source label or comment information. Numeric byte offsets are enough to reproduce the encoded instruction. A `continue` checks the current PC before executing anything. The debugger remembers a breakpoint pause so the next continue can execute that instruction once. If a branch later returns there, the same set lookup triggers again. `step N` bypasses the first PC and checks breakpoints before subsequent instructions. Reset clears the pause, state and all statistics while preserving the breakpoint set.

Each successful instruction increments one mnemonic counter. The current PC's address enters a set of visited addresses. The sum of the six branch mnemonic counters gives dynamic branches. Divide taken branches by that sum for the taken ratio. Count loads and stores separately as architectural memory operations. Debugger reads do not affect them. The default halt marker and failed instructions contribute no dynamic count. The execution limit stops repeated steps before a loop can run indefinitely. The state remains available for inspection. Cycle costs, caching, pipelining and prediction would require additional hardware models.

## Complexity and limitations

For N source instructions and L labels, assembly scans the source in linear time in its text length and stores O(N + L) records and words. A label lookup is expected O(1) using a Python dictionary. One fixed-width decode and one step use O(1) work on average. T dynamic instructions take O(T) expected execution time, with an additional constant-size 32-register trace row per step in batch mode. Breakpoint lookups and counter updates are expected O(1). Listing B breakpoints costs O(B log B) to sort them. Storage includes 32 registers, O(N) program words and visited addresses, O(M) touched store addresses and O(B) breakpoints. Mnemonic counter size is bounded by the fixed subset.

This tool has no byte loads/stores, compressed instructions, operating system, trap handler, ELF loader, pipeline or cycle model. An absent memory word reads zero, and fall-through completion is a simulator rule. These are useful for small deterministic programs and differ from a real execution environment.
