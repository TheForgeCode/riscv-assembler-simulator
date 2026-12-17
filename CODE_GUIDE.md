# RVision code guide

## 1. Follow the program

When you click **Assemble**, `web/app.js` sends the text to `web/worker.js`. The worker calls `browser_bridge.dispatch` in Pyodide. Python returns the machine words, their decoded instructions, the source line of each word, and an initial processor state. **Run** repeatedly requests a single step. The interface waits between requests so it can pause, check breakpoints, and finish showing the current instruction.

## 2. Read the assembler

Start in `Assembler.assemble_lines(source)`. In the first pass it strips comments, records label addresses, and calls `expand(line)` for pseudoinstructions. In the second pass each remaining instruction goes through `process_line` and the encoder for its format. The return value is a list of 32-character binary strings. The original source line numbers remain in `source_lines`.

For example, `li a0, 2048` becomes `lui a0, 1` followed by `addi a0, a0, -2048`. The first instruction writes 4096, the second subtracts 2048. A label immediately after this pair has an address eight bytes later. The signed low 12-bit number explains why the high part sometimes needs rounding up.

The B and J encoders calculate `target - program_counter`. They distribute the bits into the instruction layout, leaving the implicit zero bit off the wire. Try `beq x6,x7,8` and compare its encoding `0x00730463` with the inspector.

## 3. Read the simulator

`isa.decode(word)` reads the low seven opcode bits, separates the relevant fields, and returns an `Instruction` with a name, operands, and format. Its `assembly()` method is shared by the listings and the execution log. `u32` retains the low 32 bits. `signed` interprets the top bit as a sign so signed comparisons and arithmetic shifts use the correct value.

`Simulator.step()` fetches `words[pc // 4]`, decodes it, reads the source registers, and computes the next state. Ordinarily the PC increases by four because this subset uses four-byte instructions. A branch substitutes a PC-relative target when taken. A `jalr` adds its immediate to the source register and clears bit zero. Writes to x0 are discarded.

`Simulator.read_memory` and `write_memory` take byte addresses. The dictionary holds packed aligned words, so reading offset 1 uses an eight-bit shift. The write mask replaces only the requested bytes. The same backing word serves byte, halfword, and word accesses.

`Simulator.back()` pops one record. It restores the prior registers, PC, status, counters and affected memory word. It also restores the set of visited PCs by removing a PC only if that step first visited it. The bounded deque discards its oldest record when it reaches capacity.

## 4. Follow a browser action

Open `web/index.html` to see the editor, three datapath views, state panel, and inspector tabs. `web/style.css` controls layout, including the stacked mobile version.

`request(command, payload)` in `web/app.js` assigns a request ID, sends it to the worker, and resolves a promise when the matching reply arrives. `dispatch` accepts a JSON string and returns a JSON string. `renderState` updates the visible PC, registers, bytes, and statistics. A separate example lesson runs on an independent Python simulator, so checking a prediction does not change the open program.

## 5. Understand the graphics

Three.js treats the model as a scene containing a board, meshes, lights, and a camera. `web/components-3d.js` gives each component a distinct procedural shape, such as a dial for the PC and drawers for the register file. `web/analogies.js` explains how the shapes relate to processor roles. The model shows a label for the component in focus. A mesh combines a shape such as box geometry with a material that affects how light appears on its surface. `processor` in `web/processor.js` builds these objects and requests frames when a view needs updating. A ray projected from the pointer through the camera identifies the clicked component.

`components` and `routes` in `web/datapath.js` define the conceptual topology for both views. `phases(event)` converts one real execution event into fetch, decode, execute and any relevant memory, write-back or control-flow phases. Each phase identifies links to highlight and the runtime text to show. The 3D pulses travel along curves, while SVG animates the stroke of the same active routes. The register table immediately reflects the committed instruction state.

## 6. Understand deployment

`build_site.py` copies the static assets, the four Python browser modules and all `.asm` examples into `build/site`. GitHub Actions runs the test suite and stages these same files. On a successful main-branch build it uploads the directory as a Pages artifact. GitHub Pages serves it as static files. Browser-side Python runs on the visitor's device.

## 7. Functions worth explaining in a demo

| Function | Input and output | Caller |
|---|---|---|
| `Assembler.assemble_lines` | Source lines → binary words and source-line mapping | CLI assembler and browser bridge |
| `isa.decode` | 32-bit integer → decoded instruction fields | Simulator, listings, machine-code inspector |
| `Simulator.step` | Current state → committed state and step event | CLI, terminal debugger, browser bridge |
| `Simulator.back` | Undo record → restored state and success flag | Terminal debugger, browser bridge |
| `browser_bridge.dispatch` | JSON request → JSON result | Pyodide worker |
| `phases` | Step event → ordered phase text and active route IDs | Website and lesson |
| `processor` | Hosting element → model controls | Home, explorer, simulator |

## 8. Practice interview answers

- **Why RISC-V?** Its instruction formats are public and compact enough to teach with hand-verifiable examples.
- **What does the project solve?** It connects an assembly line and its bit fields to the machine state changes a learner can observe.
- **Why Python?** Lists and dictionaries make registers, memory and undo records easy to inspect. The browser runs the same code through Pyodide.
- **Why two passes?** A forward label only resolves after all earlier instructions, including expanded pseudoinstructions, have known sizes.
- **How do you know execution matches encoding?** The simulator decodes the assembler's numeric word; it never executes the source text directly.
- **Why Three.js and SVG?** Orbit and exploded view make component relationships inspectable. SVG gives labeled direction and a fallback for browsers without WebGL.
- **How does reverse stepping work?** A bounded record of each instruction stores the pre-state and only the old word for a store.
- **What stops an infinite loop?** The worker executes one instruction at a time and the Python engine enforces an instruction budget.
- **What happens after a push?** GitHub tests the code, stages the website, and publishes the test-gated Pages artifact from main.
- **What would you extend?** Add a small, independently tested directive layer or a separate pipeline teaching model with explicit cycle state.
