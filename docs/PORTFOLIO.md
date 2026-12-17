# Present RVision

**One sentence.** RVision is an interactive RISC-V lab that connects assembly, machine code and live CPU state through 3D and SVG datapaths.

**Portfolio.** Type a program, step it, and trace values through registers, the ALU and memory. RVision combines a small Python toolchain with an interactive browser workbench and a procedural processor model.

**Technical description.** RVision assembles a 37-instruction RV32I subset with a two-pass Python assembler and executes the encoded words through a shared decoder. A Pyodide Web Worker runs the same engine used by the CLI. It emits operand, memory, and control-flow events that drive Three.js and SVG views. An undo buffer supports reversible instruction stepping. GitHub Actions runs the unit tests and stages the static site for Pages.

**Resume bullets**

- Extended a Python RISC-V toolchain to assemble and execute 37 RV32I instructions and five pseudoinstructions, with reversible debugging and byte-addressed memory.
- Built a browser workbench using Pyodide, Three.js, and SVG to visualize live execution events, with test-gated GitHub Pages deployment configured in GitHub Actions.

**GitHub description.** Interactive RV32I subset simulator with reversible debugging, a bit-field inspector, and execution-driven 3D and SVG datapaths.

**Repository topics.** `risc-v`, `rv32i`, `assembler`, `computer-architecture`, `python`, `pyodide`, `threejs`, `educational-tool`, `github-pages`.

**30-second explanation.** “I started from a Python assembler and terminal simulator. RVision makes the behavior visible. I can assemble a program, inspect the exact 32-bit instruction, and show which values the CPU reads, what the ALU computes, and where the result goes. The CLI and browser run the same Python engine. When I step backward, it restores the actual machine state, including memory.”

## Two-minute demo

1. **0:00–0:20** Open the site and orbit the processor. Select the ALU in Architecture and show its inputs and output.
2. **0:20–0:50** Launch the default demo. Step through the immediate assignments and pause at the add instruction using a breakpoint.
3. **0:50–1:15** Open the add encoding. Point to rs1, rs2 and rd. Execute the instruction and show a0 becoming 12.
4. **1:15–1:40** Step the store and load. Show the word at `0x20` and its low-address byte. Step back twice to undo the load and store.
5. **1:40–2:00** Open the Fibonacci example, show a taken branch and the updated PC, then mention the local tests and how GitHub Actions stages the same engine.

**Technologies used.** Python, unittest, HTML, CSS, vanilla JavaScript, SVG, Web Workers, Pyodide, WebAssembly, Three.js, GitHub Actions, and GitHub Pages configuration.

**Contribution context.** The original project by Faizan Chaudhry supplied the two-pass assembler, decoder, simulator, terminal debugger, traces, and baseline tests. The browser workbench, instruction extensions, byte operations, and bounded undo are additions to that project. Three.js handles WebGL rendering and Pyodide supplies the browser Python runtime. This revision was developed with AI assistance.
