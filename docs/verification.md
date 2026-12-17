# Verification

```bash
python3 -m compileall -q Assembler.py Simulator.py isa.py debugger.py main.py tests
python3 -m unittest discover -s tests -v
```

The final suite passed **24 unittest cases**, with zero failures, errors or skips. Cases use subtests for multiple words and conditions. The encoding tests use 27 distinct fixed machine words covering all 18 mnemonics and additional boundary encodings.

| Check |Evidence |
|---|---|
| Encoding and decoding | Fixed specification-derived words cover all 18 mnemonics. Additional fixtures cover I/S/B/J boundary values. |
| Round trip | Each mnemonic assembles to its fixed word, decodes to canonical assembly and reassembles to the same word. |
| Execution | All 18 mnemonics exercised. Checks include signedness, wraparound, shift masks, x0, memory, branch outcomes and link addresses. |
| Faults | Tests cover invalid encodings, malformed files, misalignment, out-of-range fetch, empty input and instruction limits. |
| Debugger and breakpoints | Tests cover stepping, inspection, reset, invalid commands, EOF, pauses before execution, resumption and loop re-entry. |
| Statistics | Tests cover independently counted loops, category inputs, reads, writes, jumps, pauses, reset and execution limits. |
| Regression | Direct script commands reproduce the checked-in example binary and trace byte for byte. The unified CLI runs assembly, disassembly, batch execution and a scripted debugger session. |
| External verification | The official RV32I specification informed the fixtures. GNU RISC-V cross-assembler and Spike were unavailable, so no reference-tool comparison was run. |

The suite runs offline with the Python standard library. It covers the supported RV32I subset and the simulator conventions described in the README.
