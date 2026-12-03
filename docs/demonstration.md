# Debugging a loop

## Assemble and disassemble

```bash
python3 main.py assemble examples/loop.asm /tmp/loop.bin
head -n 3 /tmp/loop.bin
python3 main.py disassemble /tmp/loop.bin
```

Point out the backward branch at `0x2C` and the signed offset printed as `-8`. The branch targets `0x24`.

## Step, break and inspect

```bash
python3 main.py debug /tmp/loop.bin
```

Enter these commands at the debugger prompt.

```text
inst
step 2
register x10
break 0x30
continue
register x6
memory 0x10000
continue
memory 0x10000
register x7
stats
quit
```

The debugger pauses before the store at `0x30`. At that point `x6=0x00000003`, and memory at `0x10000` is zero. After continuing, both the word at `0x10000` and `x7` equal three. The report shows 14 static instructions and 17 executed, one memory read, one write, and two branches with one taken.

## Compare batch results and run the tests

```bash
python3 main.py simulate /tmp/loop.bin /tmp/loop.trace --stats
python3 -m unittest discover -s tests -v
```

Batch execution reports the same dynamic count. The test suite uses fixed instruction words to validate assembly independently of the decoder.

## Example outcomes

All values below use default simulator settings. Unlisted registers retain their starting values unless the program explicitly writes them.

| Program | Final state | Outcome and statistics |
|---|---|---|
| `input.asm` | x1=5, x2=10, x3=15, word at 0=15 | Halt marker at 0x10. Four executed, one write. The fixed dump window excludes address zero. |
| `loop.asm` | x5=0, x6=x7=3, x10=0x10000, word at 0x10000=3 | Completed at 0x38. Seventeen executed, two branches with one taken, one read and one write. |
| `logic.asm` | x5=0xFFFFFFFF, x6=x7=x8=3, x9=0, x10=1, x11=0x1FFFFFFF, x12=4. Memory untouched. | Completed at 0x20. Eight executed. |
| `call.asm` | x1=x5=x6=8. Memory untouched. | Completed at 0x18. Six executed, three jumps. |
