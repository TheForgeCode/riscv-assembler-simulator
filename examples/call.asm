addi x5, x0, 7
jal ra, increment
jal x0, finish
increment: addi x5, x5, 1
jalr x0, ra, 0
finish: addi x6, x5, 0
