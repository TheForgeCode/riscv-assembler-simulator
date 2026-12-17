# Sample RISC-V program
# Computes (5 + 10), stores result in memory, and halts

addi x1, x0, 5
addi x2, x0, 10
add  x3, x1, x2
sw   x3, 0(x0)

end:
beq x0, x0, end

