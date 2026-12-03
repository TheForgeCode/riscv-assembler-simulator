# Build the trace dump base address (0x10000) by doubling 1024 six times.
addi x10, x0, 1024
add x10, x10, x10
add x10, x10, x10
add x10, x10, x10
add x10, x10, x10
add x10, x10, x10
add x10, x10, x10
addi x5, x0, 2
addi x6, x0, 0
loop: add x6, x6, x5
addi x5, x5, -1
bne x5, x0, loop
sw x6, 0(x10)
lw x7, 0(x10)
