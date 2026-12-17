# Compute Fibonacci(10) without multiplication.
li t0, 10
li a0, 0
li t1, 1
loop:
    add t2, a0, t1
    mv a0, t1
    mv t1, t2
    addi t0, t0, -1
    bne t0, zero, loop
