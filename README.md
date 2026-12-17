# RVision | Interactive RISC-V Architecture Simulator

RVision is an interactive educational simulator and Python toolchain for a subset of the RISC-V RV32I instruction set. It connects assembly code, binary instruction encoding, processor execution and architectural state with interactive 2D and 3D visualizations.

<!-- Add your deployed GitHub Pages URL here:
[Launch RVision](YOUR_DEPLOYED_URL)
-->

**Built with:** Python, JavaScript, Three.js, Pyodide and SVG

![RVision interactive 3D processor model](docs/screenshots/home.png)

## Features

| Feature | Description |
| --- | --- |
| Assembly toolchain | Assemble RISC-V source into 32-bit machine instructions and disassemble machine words back into assembly. |
| Interactive simulator | Step through programs and inspect the program counter, registers, memory, operands and branch decisions. |
| Visual architecture | Explore an interactive 3D processor model or an SVG datapath with directed signal paths. |
| Debugging | Set address breakpoints, run or step through instructions, undo execution and inspect state. |
| Instruction encoding | Inspect opcode, register fields and immediate bits from assembly, binary or hexadecimal instructions. |
| Learning mode | Explore short architecture lessons and check predictions against the execution engine. |
| Terminal tools | Assemble, simulate, disassemble and debug programs directly from the command line. |

## Interactive simulator

![RVision simulator displaying assembly, the datapath and register state](docs/screenshots/simulator.png)

The browser interface provides an assembly editor alongside machine code, a conceptual datapath and live processor state. The default example stores 12 at address `0x20` and loads it back into register `a1`.

### Execution controls

- **Assemble:** Compile source assembly into machine instructions.
- **Step and Run:** Execute one instruction or continue until a breakpoint or execution stop.
- **Back:** Undo up to 512 recent execution steps, restoring memory, registers and counters.
- **Reset:** Clear execution state and initialized memory while retaining the program and breakpoints.
- **Breakpoints:** Pause execution before a selected instruction address.

### Architecture visualization

The 3D model represents processor components using simple physical analogies:

- Program counter: an address dial.
- Instruction memory: an instruction reel.
- Register file: a set of drawers.
- Arithmetic logic unit: a calculator with two inputs.
- Data memory: a stack.

Components can be inspected individually, rotated, zoomed and explored in an exploded view. The SVG view provides another way to follow the conceptual datapath.

The interface also includes light, dark and system themes, an instruction encoding inspector and a memory viewer.

## Run locally

### Requirements

- Python 3.10 or newer
- A modern web browser

No external Python packages, backend service, Node.js build framework or API keys are required.

Clone the repository and launch the local browser interface:

```bash
git clone https://github.com/TheForgeCode/riscv-assembler-simulator.git
cd riscv-assembler-simulator

python3 build_site.py
python3 -m http.server 8000 --directory build/site
```

Open [http://localhost:8000/](http://localhost:8000/) and select **Simulator**.

Run the regression tests from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

## Terminal toolchain

The Python toolchain also works independently of the browser interface.

```bash
# Assemble a program
python3 main.py assemble examples/datapath.asm /tmp/rvision.bin

# Decode the generated machine instructions
python3 main.py disassemble /tmp/rvision.bin

# Simulate and generate an execution trace
python3 main.py simulate /tmp/rvision.bin /tmp/rvision.trace --standard --stats

# Start the interactive debugger
python3 main.py debug /tmp/rvision.bin --standard
```

The original entry points, `Assembler.py` and `Simulator.py`, remain available. Machine-word files contain one binary or hexadecimal word per line.

### Debugger commands

| Command | Description |
| --- | --- |
| `step` | Execute the current instruction. |
| `continue` | Run until a breakpoint or execution stop. |
| `back` | Restore the previous execution state. |
| `break 0x8` | Add a breakpoint at the specified address. |
| `registers` | Display register values. |
| `memory 0x20` | Inspect memory at the specified address. |
| `stats` | Display execution statistics. |
| `quit` | Exit the debugger. |

## Supported instructions

RVision models a subset of RV32I, including the following instruction formats:

| Format | Instructions |
| --- | --- |
| R | `add`, `sub`, `and`, `or`, `xor`, `slt`, `sltu`, `sll`, `srl`, `sra` |
| I | `addi`, `andi`, `ori`, `xori`, `slti`, `sltiu`, `slli`, `srli`, `srai`, `lb`, `lbu`, `lh`, `lhu`, `lw`, `jalr` |
| S | `sb`, `sh`, `sw` |
| B | `beq`, `bne`, `blt`, `bge`, `bltu`, `bgeu` |
| U | `lui`, `auipc` |
| J | `jal` |
| Pseudoinstructions | `li`, `mv`, `nop`, `j`, `ret` |

The assembler supports both numeric register names (`x0` through `x31`) and ABI aliases such as `zero`, `ra` and `a0`. Branch and direct jump targets can be labels or PC-relative byte offsets. Comments begin with `#`.

See the [instruction reference](docs/instruction_reference.md) for instruction semantics.

## System architecture

The Python execution engine supports both the terminal debugger and browser simulator. In the browser, Pyodide and a Web Worker connect execution state to the visual interface.

```mermaid
flowchart TD
    S["RISC-V assembly source"] --> A["Python assembler"]
    A --> W["32-bit machine instructions"]
    W --> D["Shared instruction decoder"]
    D --> DIS["Disassembly output"]
    D --> E["Python execution engine"]
    E --> P["Processor state and execution statistics"]
    P --> T["Terminal debugger"]
    P --> Q["Browser Web Worker"]
    Q --> V["SVG datapath and Three.js model"]
```

| Component | Responsibility |
| --- | --- |
| `Assembler.py` | Parse assembly, resolve labels and generate machine instructions. |
| `isa.py` | Load and decode machine words. |
| `Simulator.py` | Execute instructions and maintain architectural state. |
| `debugger.py` | Provide interactive debugging commands and breakpoints. |
| `main.py` | Expose the command-line toolchain. |
| `web/` | Browser interface and visualization assets. |
| `build_site.py` | Prepare the static browser application. |
| `tests/` | Automated regression tests. |

## Scope and limitations

RVision is an instruction-level educational model, not a cycle-accurate processor emulator. It models 32-bit registers, a 32-bit data address space, naturally aligned little-endian memory and fixed four-byte instructions.

The visual datapath explains architectural execution and does not represent actual hardware timing.

The simulator does not model pipeline timing, privileged execution, traps, system calls, compressed instructions or assembler directives.

The browser uses standard execution mode. The terminal toolchain retains the original course convention by default: the stack pointer starts at 380 and a taken zero-offset branch acts as a halt marker. Use `--standard` for standard initialization and branch behaviour.

## Documentation

- [Instruction reference](docs/instruction_reference.md)
- [Technical architecture](docs/ARCHITECTURE.md)
- [Implementation and code guide](CODE_GUIDE.md)
- [GitHub Pages deployment](docs/DEPLOYMENT.md)
- [Verification and limitations](docs/VERIFICATION-RVISION.md)

## Author and credits

**Faizan Chaudhry**

RVision builds on the original RISC-V assembly toolchain and simulator, extending it with interactive execution and educational visualization.

Third-party licenses:
- [Three.js](web/vendor/three/LICENSE)
- [Pyodide](web/vendor/pyodide/LICENSE)
- [CPython](web/vendor/pyodide/CPYTHON-LICENSE)

Instruction behaviour follows the [RISC-V Unprivileged ISA specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html).
