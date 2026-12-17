# Technical architecture

## Source ownership

`Assembler.py` owns mnemonic metadata and operand encoding. `isa.py` uses that metadata to decode words and format disassembly. `Simulator.py` owns execution, byte-addressed data memory, event details, statistics, and undo. `main.py` dispatches terminal commands. `debugger.py` handles CLI presentation. `browser_bridge.py` handles the thin browser protocol. No JavaScript implementation of the ISA is maintained.

## Behavior and state boundaries

- Instruction memory is an immutable tuple of 32-bit words. Valid fetches are aligned and within the assembled image. Sequential fall-through completes the run; invalid explicit transfers report an error.
- Registers keep unsigned bit patterns. Signed operations reinterpret those patterns at the point of use. x0 ignores writes. Addresses and arithmetic wrap to 32 bits.
- Data memory uses sparse packed words supporting aligned byte, halfword, and word operations, including byte updates that preserve neighbors. It is separate from instruction memory. Reading unwritten bytes gives zero.
- Instruction commits update the PC, architectural state, counters, and tracked addresses. Invalid decode or alignment produces a diagnostic. Explicit transfers to an unloaded target preserve the source instruction's commit and report the failed fetch.
- The browser and CLI debugger retain 512 undo records. The batch CLI does not record history. The browser displays the latest 80 log entries and a selectable eight-word memory window.
- A worker reply describes the previous address, exact word, decoded text, source values, destination result, memory access, branch outcome and resulting PC. The frontend schedules conceptual phases from it.
- The browser stores breakpoints as machine addresses, clears them on reassembly, and preserves them on reset. A run paused at a breakpoint bypasses that same address once. Two machine words can share a source line after expansion.

## Changes from the originals

Both supplied archives contained the same original Python source and 24 passing tests. The refactor built on that source and preserved terminal commands, the original course mode, and byte-for-byte golden output fixtures. It extended input from decimal literals to decimal, hex and binary, added 19 instructions and five pseudoinstructions, and made word-backed memory addressable by byte and halfword. Browser execution, live visualizations, bounded undo, examples, and CI were added. Third-party browser runtimes are pinned and served locally with the app.

No git history is embedded in the distribution. Apply the update to your existing checkout to retain its history and authorship.
