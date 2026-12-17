# RVision verification

## Tests run

`python3 -m unittest discover -s tests -v` passed 31 tests on Python 3.12. The suite includes the original regression tests, hand-composed reference encodings for all 37 mnemonics, branch and jump boundaries, legacy binary and trace fixtures, all seven browser examples, byte order, partial stores, alignment, pseudoinstruction expansion, undo, and browser JSON events.

The static build was tested with Chromium under a nested `/RVision/` path. Checks covered runtime loading, run and pause, single-step and back, breakpoint resume, invalid source and memory faults, byte inspection and initialized memory, format decoding, execution statistics, keyboard shortcuts, SVG/Three.js switching, model controls, the learning prediction, an About link, mobile layout, reduced motion, and the WebGL fallback. The redesign check also verified that selecting the ALU shows a single analogy label and that the label toggle hides it. Screenshots show the actual desktop, mobile, and architecture views.

## Deliberate limits

- 37 base integer instructions with no system, fence, trap, compressed, extension, or privileged instruction support. There are no data directives or assembler macros beyond the five documented pseudoinstructions.
- The processor illustrations show conceptual phases at instruction granularity. They do not represent a transistor floorplan, clock cycles, caches, or a hardware pipeline.
- The browser limits assembly to 100,000 characters, defaults to 10,000 executed instructions, and allows a budget up to 100,000. Only the latest 512 instructions or faults can be undone.
- The browser layout uses fixed inspector groupings. Resize handles, a light theme, persistent learning progress, exportable execution reports, and a demo GIF are omitted.
- The browser checks used Chromium at desktop and narrow mobile dimensions. No public GitHub Pages deployment was run or verified from this workspace.
