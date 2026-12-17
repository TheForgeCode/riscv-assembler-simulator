<<<<<<< HEAD
# RVision · Interactive RISC-V Architecture Simulator

RVision puts assembly, machine code, and processor state beside a live conceptual datapath. Step through a program to see its operands, branch decisions, memory accesses, and register writes. Explore the 3D model through distinct physical analogies: an address dial for the program counter, drawers for registers, a two-input calculator for the ALU, and a stack for memory. Select a component to see its role, or switch to the SVG diagram to follow directed paths.

![RVision processor model showing an address dial, instruction reel, register drawers, calculator, and memory stack](docs/screenshots/home.png)

## Run locally

You need Python 3.10 or newer and a modern browser. The runtime files are included. Python dependencies, a backend, a build framework, and API keys are unnecessary.

```bash
python3 -m unittest discover -s tests -v
python3 build_site.py
python3 -m http.server 8000 --directory build/site
```

Open [http://localhost:8000/](http://localhost:8000/). Open **Simulator**, then step the default program or edit its source and click **Assemble**. The demo writes 12 to address `0x20` and loads it into `a1`.

- Click a circle in **Machine code** to stop before that address. **Run** resumes through the paused address once.
- Select an instruction to inspect opcode, register fields, and immediate bits. The **Encoding** tab also accepts 32 binary digits or a hexadecimal word.
- **Back** restores up to 512 recent steps, including memory and counters. **Reset** clears execution state and initialized memory while retaining the current program and its breakpoints.
- **Memory** shows eight words and their bytes. Initialize a word before the first instruction. Inspect the memory address used by your program.
- **Architecture** offers component descriptions, an exploded view, rotation, and zoom. Use **Learn** for short lessons and an engine-checked prediction.

![RVision simulator showing assembly, the processor datapath, and registers](docs/screenshots/simulator.png)

Choose **Light**, **Dark**, or **System** from the header theme menu. The browser remembers your selection across visits.

## Terminal toolchain

```bash
python3 main.py assemble examples/datapath.asm /tmp/rvision.bin
python3 main.py disassemble /tmp/rvision.bin
python3 main.py simulate /tmp/rvision.bin /tmp/rvision.trace --standard --stats
python3 main.py debug /tmp/rvision.bin --standard
```

In the debugger, try `break 0x8`, `continue`, `step`, `back`, `registers`, `memory 0x20`, `stats`, and `quit`. The original direct entry points `Assembler.py` and `Simulator.py` remain available. Machine-word files use one binary or hex word per line.

## Supported scope

| Format | Instructions |
|---|---|
| R | `add sub and or xor slt sltu sll srl sra` |
| I | `addi andi ori xori slti sltiu slli srli srai lb lbu lh lhu lw jalr` |
| S | `sb sh sw` |
| B | `beq bne blt bge bltu bgeu` |
| U | `lui auipc` |
| J | `jal` |
| Pseudoinstructions | `li mv nop j ret` |

Use `x0` through `x31` or ABI aliases such as `zero`, `ra`, and `a0`. Comments start with `#`. Branch and direct jump targets can be labels or PC-relative byte offsets. See the [instruction reference](docs/instruction_reference.md).

This is an instruction-level model of an RV32I subset with a 32-bit data address space and program text starting at zero. It models naturally aligned little-endian memory, fixed four-byte instructions, and linear fall-through. It does not model pipeline timing, instruction/data coherence, privileged execution, traps, system calls, compressed instructions, or assembler directives. The browser starts in standard mode. The CLI defaults to the original course convention, which sets `sp=380` and treats a taken zero-offset branch as a halt marker.
=======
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
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef

## Architecture

```mermaid
flowchart TD
<<<<<<< HEAD
    S["Assembly source"] --> A["Python assembler"]
    A --> W["32-bit words"]
    W --> D["Shared decoder"]
    D --> E["Python step and undo"]
    E --> T["Terminal debugger"]
    E --> Q["Web Worker events"]
    Q --> V["SVG and Three.js views"]
```

- [Code guide and interview prep](CODE_GUIDE.md)
- [Technical design](docs/ARCHITECTURE.md)
- [Integration and GitHub Pages deployment](docs/DEPLOYMENT.md)
- [Demo script and portfolio copy](docs/PORTFOLIO.md)
- [Verification and limitations](docs/VERIFICATION-RVISION.md)

## Credits

Original RISC-V Assembly Toolchain and Interactive Simulator by **Faizan Chaudhry**. The supplied archives contained no project license. Confirm the repository's licensing and any course publication rules before making it public. Third-party notices are included with [Three.js 0.160.1](web/vendor/three/LICENSE) and [Pyodide 0.27.7](web/vendor/pyodide/LICENSE), along with the [CPython license](web/vendor/pyodide/CPYTHON-LICENSE). The instruction semantics follow the [RISC-V Unprivileged ISA specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html).
=======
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
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
