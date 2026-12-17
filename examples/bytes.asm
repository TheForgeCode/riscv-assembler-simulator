# A word in memory is four independently addressable bytes.
li t0, 0x12345680
sw t0, 0(zero)
lbu a0, 0(zero)
lb a1, 0(zero)
lhu a2, 2(zero)
