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

## Architecture

```mermaid
flowchart TD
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
