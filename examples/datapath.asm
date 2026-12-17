# Add two values, then pass the result through data memory.
li t0, 7
li t1, 5
add a0, t0, t1
sw a0, 0x20(zero)
lw a1, 0x20(zero)
