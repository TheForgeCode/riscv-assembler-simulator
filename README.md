# RISC-V Assembly Toolchain and Interactive Simulator

A Python assembler, disassembler and instruction-level simulator for 18 RV32I instructions. It includes an interactive terminal debugger, address breakpoints, batch execution traces and dynamic instruction statistics.

## Quick start

Requires Python 3.10 or newer. Run from the repository root. The Python standard library supplies all runtime and test dependencies.

```bash
python3 main.py assemble examples/loop.asm /tmp/loop.bin
python3 main.py disassemble /tmp/loop.bin
python3 main.py simulate /tmp/loop.bin /tmp/loop.trace --stats
python3 main.py debug /tmp/loop.bin
python3 -m unittest discover -s tests -v
```

You can also run the assembler and simulator directly.

```bash
python3 Assembler.py examples/input.asm /tmp/input.bin
python3 Simulator.py /tmp/input.bin /tmp/input.trace
```

The assembler emits one 32-character binary word per line. The simulator, disassembler and debugger accept that text or hexadecimal words, either eight unprefixed digits or one to eight digits after `0x`. Blank lines are ignored. Use `main.py COMMAND --help` for argument details. The disassembler prints the address, hexadecimal word and normalized assembly, with signed byte offsets for branches and direct jumps. It annotates valid-width unsupported words. The simulator stops on an unsupported instruction.

## Supported instructions

| Form | Instructions |
|---|---|
| R | `add sub and or xor slt srl` |
| I | `addi lw jalr` |
| S | `sw` |
| B | `beq bne blt bge bltu bgeu` |
| J | `jal` |

Use `x0` through `x31` or ABI aliases. Assembly immediates are decimal. Use `lw rd, offset(rs1)`, `sw rs2, offset(rs1)` and `jalr rd, rs1, immediate`. Branches and `jal` accept labels or signed offsets from the instruction's own PC. Use `#` for comments. See the [instruction reference](docs/instruction_reference.md) for ranges and semantics.

## Architecture

```mermaid
flowchart TD
    SRC["Assembly source"] --> ASM["Two-pass assembler"]
    ASM --> WORDS["Text machine words"]
    WORDS --> DEC["Shared decoder"]
    DEC --> DIS["Disassembly listing"]
    DEC --> SIM["Simulator step"]
    SIM --> STATE["PC, registers and memory"]
    SIM --> STAT["Execution statistics"]
    DBG["Debugger and breakpoints"] --> SIM
    DBG --> STATE
    STAT --> DBG
```

`Assembler.py` handles assembly, `isa.py` word loading and decoding, `Simulator.py` execution and statistics, `debugger.py` commands, and `main.py` CLI dispatch. The [design notes](docs/design.md) explain execution and state ownership.

## Debugger

| Command | Behavior |
|---|---|
| `step [N]`, `s [N]` | Execute the current instruction, including at a breakpoint. For additional steps, stop before another breakpoint. |
| `continue`, `c` | Run to a breakpoint or execution stop. After a breakpoint pause, bypass that address once. A loop can hit it again. |
| `break ADDRESS`, `breakpoints` | Add a breakpoint or list breakpoints. Adding the same address twice is harmless. |
| `delete ADDRESS`, `clear` | Remove one breakpoint or all breakpoints. |
| `registers`, `regs`, `register NAME` | Show all register bit patterns or one named register. |
| `memory ADDRESS [COUNT]` | Show up to 256 consecutive aligned 4-byte words. |
| `pc`, `instruction` or `inst`, `disassemble` | Inspect the PC, current instruction or whole program. |
| `stats`, `reset` | Print statistics or reset execution and counters while retaining breakpoints. |
| `help [COMMAND]`, `quit` or `q` | Show help or leave the debugger. EOF also exits. |

Addresses accept decimal or `0x` hexadecimal. Breakpoint addresses must identify loaded instructions. Ctrl-C returns to the prompt with the current state.

## Execution model

- Instructions start at byte address zero. Each sequential instruction advances four bytes. Trace rows contain the resulting PC and all 32 registers as `0b` plus 32 digits.
- By default, `x2` starts at 380 and a **taken** zero-offset conditional branch stops at its own address as a halt marker. The trace includes its state, and execution statistics exclude it. With `--standard`, registers start at zero and that branch follows ordinary branch semantics.
- Sparse aligned word memory accepts any 32-bit word address and returns zero for unwritten words. The trace dump shows 32 words at `0x00010000` through `0x0001007C`. Debugger inspection covers the full modeled word range.
- Linear fall-through completes execution. Invalid or unsupported instructions, misaligned targets, and transfers outside the loaded program report errors. The default instruction budget is 100,000. Set `--limit N` on simulation or debugger startup. A stopped session remains inspectable and can be reset.
- Statistics count successful dynamic instructions, unique PCs, memory operations, branches, jumps and instruction categories. Each mnemonic belongs to one category. Branch taken percentage uses executed branches as the denominator.

The project models a subset of RV32I and sparse word memory. Future extensions include more instructions, byte-addressable memory and richer trace comparison. The current instruction-level statistics describe architectural execution and do not measure hardware cycles.

## Examples and verification

The [five-minute demo](docs/demonstration.md) includes expected results for all four programs. The [verification report](docs/verification.md) covers golden encodings and regression results. The [implementation guide](docs/implementation.md) explains the encodings and execution path with worked examples.

## Author

Faizan Chaudhry
