import sys

def int_to_32bit_bin(value):
    return "0b" + "{:032b}".format(value & 0xFFFFFFFF)

def extend_sign(number, bit_count):
    if number & (1 << (bit_count - 1)):
        number -= (1 << bit_count)
    return number

def parse_I_format(instruction):
    destination = (instruction >> 7) & 0x1F
    func_code = (instruction >> 12) & 0x7
    source1 = (instruction >> 15) & 0x1F
    immediate = extend_sign((instruction >> 20) & 0xFFF, 12)
    return destination, func_code, source1, immediate

def parse_R_format(instruction):
    dest_reg = (instruction >> 7) & 0x1F
    func3 = (instruction >> 12) & 0x7
    src_reg1 = (instruction >> 15) & 0x1F
    src_reg2 = (instruction >> 20) & 0x1F
    func7 = (instruction >> 25) & 0x7F
    return dest_reg, func3, src_reg1, src_reg2, func7

def parse_B_format(instruction):
    func3 = (instruction >> 12) & 0x7
    reg1 = (instruction >> 15) & 0x1F
    reg2 = (instruction >> 20) & 0x1F
    offset = (((instruction >> 31) & 0x1) << 12) | \
             (((instruction >> 7) & 0x1) << 11) | \
             (((instruction >> 25) & 0x3F) << 5) | \
             (((instruction >> 8) & 0xF) << 1)
    offset = extend_sign(offset, 13)
    return func3, reg1, reg2, offset

def parse_J_format(instruction):
    dest = (instruction >> 7) & 0x1F
    jump_offset = (((instruction >> 31) & 0x1) << 20) | \
                  (((instruction >> 21) & 0x3FF) << 1) | \
                  (((instruction >> 20) & 0x1) << 11) | \
                  (((instruction >> 12) & 0xFF) << 12)
    jump_offset = extend_sign(jump_offset, 21)
    return dest, jump_offset

def parse_S_format(instruction):
    src1 = (instruction >> 15) & 0x1F
    src2 = (instruction >> 20) & 0x1F
    imm_value = ((instruction >> 25) << 5) | ((instruction >> 7) & 0x1F)
    imm_value = extend_sign(imm_value, 12)
    return src1, src2, imm_value

def process_instruction(instr_value, regs, mem, current_pc):
    op = instr_value & 0x7F
    next_pc = 4
    should_halt = False

    if op == 0x33:
        rd, f3, rs1, rs2, f7 = parse_R_format(instr_value)
        if f3 == 0 and f7 == 0:
            regs[rd] = (regs[rs1] + regs[rs2]) & 0xFFFFFFFF
        elif f3 == 0 and f7 == 0x20:
            regs[rd] = (regs[rs1] - regs[rs2]) & 0xFFFFFFFF
        elif f3 == 2 and f7 == 0:
            val1 = regs[rs1] if regs[rs1] < 0x80000000 else regs[rs1] - 0x100000000
            val2 = regs[rs2] if regs[rs2] < 0x80000000 else regs[rs2] - 0x100000000
            regs[rd] = 1 if val1 < val2 else 0
        elif f3 == 5 and f7 == 0:
            shift_amt = regs[rs2] & 0x1F
            regs[rd] = (regs[rs1] & 0xFFFFFFFF) >> shift_amt
        elif f3 == 6 and f7 == 0:
            regs[rd] = regs[rs1] | regs[rs2]
        elif f3 == 7 and f7 == 0:
            regs[rd] = regs[rs1] & regs[rs2]
        else:
            print("Unknown R-format instruction.")
    elif op == 0x63:
        f3, rs1, rs2, offset = parse_B_format(instr_value)
        if f3 == 0:
            if regs[rs1] == regs[rs2]:
                if offset == 0:
                    should_halt = True
                else:
                    next_pc = offset
        elif f3 == 1:
            if regs[rs1] != regs[rs2]:
                if offset == 0:
                    should_halt = True
                else:
                    next_pc = offset
        elif f3 == 4:
            val1 = regs[rs1] if regs[rs1] < 0x80000000 else regs[rs1] - 0x100000000
            val2 = regs[rs2] if regs[rs2] < 0x80000000 else regs[rs2] - 0x100000000
            if val1 < val2:
                if offset == 0:
                    should_halt = True
                else:
                    next_pc = offset
        else:
            print("Unknown B-format instruction.")
    
    elif op == 0x23:
        rs1, rs2, imm = parse_S_format(instr_value)
        if ((instr_value >> 12) & 0x7) == 2:
            addr = (regs[rs1] + imm) & 0xFFFFFFFF
            mem[addr] = regs[rs2]
        else:
            print("Unknown S-format instruction.")
    
    elif op in [0x13, 0x67, 0x3]:
        rd, f3, rs1, imm = parse_I_format(instr_value)
        if f3 == 0 and op == 0x13:
            regs[rd] = (regs[rs1] + imm) & 0xFFFFFFFF
        elif f3 == 0 and op == 0x67:
            temp = current_pc
            next_pc = (regs[rs1] + imm) & (~0x1) 
            next_pc -= current_pc - 4
            regs[rd] = temp
        elif f3 == 2 and op == 0x3:
            addr = (regs[rs1] + imm) & 0xFFFFFFFF
            regs[rd] = mem.get(addr, 0)
        else:
            print("Unknown I-format instruction.")
    elif op == 0x6F:
        rd, offset = parse_J_format(instr_value)
        if rd != 0:
            regs[rd] = (current_pc) & 0xFFFFFFFF
        next_pc = offset
    else:
        print("Unrecognized opcode.")

    regs[0] = 0
    return next_pc, should_halt

def create_trace_entry(pc_value, reg_values):
    reg_data = " ".join(int_to_32bit_bin(r) for r in reg_values)
    return f"{int_to_32bit_bin(pc_value)} {reg_data}"

def generate_memory_output(memory_data):
    output = []
    for address in range(0x00010000, 0x00010080, 4):
        output.append(f"0x{address:08X}:{int_to_32bit_bin(memory_data[address])}")
    return output

input_filename = sys.argv[1]
output_filename = sys.argv[2]

with open(input_filename, 'r') as input_file:
    code_lines = [line.strip() for line in input_file if line.strip()]

instruction_memory = {4 * (i + 1): code_lines[i] for i in range(len(code_lines))}
register_file = [0] * 32
register_file[2] = 380
program_counter = 4

data_memory = {addr: 0 for addr in range(0x00010000, 0x00010080, 4)}

trace_data = []

while program_counter in instruction_memory:
    instruction = instruction_memory[program_counter]
    instruction_value = int(instruction, 2)
    pc_change, halt_flag = process_instruction(instruction_value, register_file, data_memory, program_counter)
    if halt_flag:
        break
    program_counter += pc_change
    trace_data.append(create_trace_entry(program_counter-4, register_file))

program_counter -= pc_change
trace_data.append(create_trace_entry(program_counter, register_file))

trace_data.extend(generate_memory_output(data_memory))

with open(output_filename, 'w') as output_file:
    for entry in trace_data:
        output_file.write(entry + "\n")
        
print("Execution finished. Results saved to", output_filename)