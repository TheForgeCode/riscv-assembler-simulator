import sys
import re
from typing import Dict, Iterable, Optional

INSTRUCTION_FORMATS = {
    "R": {
        "add": (0b0110011, 0b000, 0b0000000),
        "sub": (0b0110011, 0b000, 0b0100000),
        "and": (0b0110011, 0b111, 0b0000000),
        "or":  (0b0110011, 0b110, 0b0000000),
        "xor": (0b0110011, 0b100, 0b0000000),
        "slt": (0b0110011, 0b010, 0b0000000),
        "srl": (0b0110011, 0b101, 0b0000000)
    },
    "I": {
        "addi": (0b0010011, 0b000),
        "lw":   (0b0000011, 0b010),
        "jalr": (0b1100111, 0b000)
    },
    "S": {
        "sw": (0b0100011, 0b010)
    },
    "B": {
        "beq": (0b1100011, 0b000),
        "bne": (0b1100011, 0b001),
        "blt": (0b1100011, 0b100),
        "bge": (0b1100011, 0b101),
        "bltu": (0b1100011, 0b110),
        "bgeu": (0b1100011, 0b111)
    },
    "J": {
        "jal": 0b1101111
    }
}

<<<<<<< HEAD
INSTRUCTION_FORMATS["R"].update(sll=(0x33, 1, 0), sltu=(0x33, 3, 0), sra=(0x33, 5, 32))
INSTRUCTION_FORMATS["I"].update(slti=(0x13, 2), sltiu=(0x13, 3), xori=(0x13, 4),
                               ori=(0x13, 6), andi=(0x13, 7))
INSTRUCTION_FORMATS["I"].update(lb=(3, 0), lh=(3, 1), lbu=(3, 4), lhu=(3, 5))
INSTRUCTION_FORMATS["S"].update(sb=(0x23, 0), sh=(0x23, 1))
INSTRUCTION_FORMATS["Shift"] = {"slli": (0x13, 1, 0), "srli": (0x13, 5, 0), "srai": (0x13, 5, 32)}
INSTRUCTION_FORMATS["U"] = {"lui": 0x37, "auipc": 0x17}
LOAD_WIDTH = {"lb": 1, "lbu": 1, "lh": 2, "lhu": 2, "lw": 4}
STORE_WIDTH = {"sb": 1, "sh": 2, "sw": 4}


def number(token):
    """Accept ordinary decimal as well as explicit hexadecimal and binary."""
    return int(token, 10) if re.fullmatch(r"[+-]?\d+", token) else int(token, 0)


def expand(line):
    """Expand before counting addresses so labels see the final instruction sizes."""
    name = line.split()[0].lower()
    if name not in ("li", "mv", "nop", "j", "ret"):
        return [line]
    parts = re.split(r"[,\s]+", line)
    operands = parts[1:]
    counts = {"li": 2, "mv": 2, "nop": 0, "j": 1, "ret": 0}
    if len(operands) != counts[name] or re.search(r",\s*(,|$)|^[^\s,]+\s*,", line):
        raise ValueError(f"Wrong operands for {name}")
    if name == "nop":
        return ["addi x0,x0,0"]
    if name == "ret":
        return ["jalr x0,ra,0"]
    if name == "j":
        return [f"jal x0,{operands[0]}"]
    if name == "mv":
        return [f"addi {operands[0]},{operands[1]},0"]
    rd, literal = operands
    value = number(literal)
    if not -(1 << 31) <= value < 1 << 32:
        raise ValueError("li expects a 32-bit integer")
    if value >= 1 << 31:
        value -= 1 << 32
    if -2048 <= value <= 2047:
        return [f"addi {rd},x0,{value}"]
    # Round up when the signed low 12 bits would otherwise subtract 4096.
    high = (value + 2048) >> 12
    low = value - (high << 12)
    return [f"lui {rd},{high & 0xFFFFF}", f"addi {rd},{rd},{low}"]


=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
REGISTER_MAP = {
    "zero": 0,  "x0": 0,
    "ra": 1,    "x1": 1,
    "sp": 2,    "x2": 2,
    "gp": 3,    "x3": 3,
    "tp": 4,    "x4": 4,
    "t0": 5,    "x5": 5,
    "t1": 6,    "x6": 6,
    "t2": 7,    "x7": 7,
    "s0": 8,    "fp": 8,  "x8": 8,
    "s1": 9,    "x9": 9,
    "a0": 10,   "x10": 10,
    "a1": 11,   "x11": 11,
    "a2": 12,   "x12": 12,
    "a3": 13,   "x13": 13,
    "a4": 14,   "x14": 14,
    "a5": 15,   "x15": 15,
    "a6": 16,   "x16": 16,
    "a7": 17,   "x17": 17,
    "s2": 18,   "x18": 18,
    "s3": 19,   "x19": 19,
    "s4": 20,   "x20": 20,
    "s5": 21,   "x21": 21,
    "s6": 22,   "x22": 22,
    "s7": 23,   "x23": 23,
    "s8": 24,   "x24": 24,
    "s9": 25,   "x25": 25,
    "s10": 26,  "x26": 26,
    "s11": 27,  "x27": 27,
    "t3": 28,   "x28": 28,
    "t4": 29,   "x29": 29,
    "t5": 30,   "x30": 30,
    "t6": 31,   "x31": 31
}

def register_to_number(reg: str) -> int:
    if reg not in REGISTER_MAP:
        raise ValueError(f"Invalid register: {reg}")
    return REGISTER_MAP[reg]

def to_binary(value: int, width: int) -> str:
    """Convert a number to a binary string of a given width."""
    return format(value & ((1 << width) - 1), f'0{width}b')

class Assembler:
    def __init__(self):
        self.symbol_table: Dict[str, int] = {}
        self.program_counter = 0
        self.line_number = 0

    def process_line(self, line: str) -> Optional[str]:
        line = re.sub(r'#.*$', '', line).strip()
        if not line:
            return None

        if re.search(r",\s*(,|$)|^[^\s,]+\s*,", line):
            raise ValueError(f"Error on line {self.line_number}: misplaced comma")
        parts = re.split(r'[,\s]+', line.strip())
        opcode = parts[0].lower()
        operands = parts[1:]

        try:
            if opcode in INSTRUCTION_FORMATS["R"]:
                return self.encode_r_type(opcode, operands)
            elif opcode in INSTRUCTION_FORMATS["I"]:
                return self.encode_i_type(opcode, operands)
<<<<<<< HEAD
            elif opcode in INSTRUCTION_FORMATS["Shift"]:
                return self.encode_shift(opcode, operands)
            elif opcode in INSTRUCTION_FORMATS["U"]:
                return self.encode_upper(opcode, operands)
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            elif opcode in INSTRUCTION_FORMATS["S"]:
                return self.encode_s_type(opcode, operands)
            elif opcode in INSTRUCTION_FORMATS["B"]:
                return self.encode_b_type(opcode, operands)
            elif opcode in INSTRUCTION_FORMATS["J"]:
                return self.encode_j_type(opcode, operands)
            else:
                raise ValueError(f"Unknown instruction: {opcode}")
        except ValueError as e:
            raise ValueError(f"Error on line {self.line_number}: {str(e)}") from e

<<<<<<< HEAD
    def encode_shift(self, opcode, operands):
        if len(operands) != 3:
            raise ValueError(f"{opcode} requires three operands")
        rd, rs1 = map(register_to_number, operands[:2])
        amount = number(operands[2])
        if not 0 <= amount < 32:
            raise ValueError("Shift amount must be 0 through 31")
        op, funct3, funct7 = INSTRUCTION_FORMATS["Shift"][opcode]
        word = (funct7 << 25) | (amount << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | op
        return to_binary(word, 32)

    def encode_upper(self, opcode, operands):
        if len(operands) != 2:
            raise ValueError(f"{opcode} requires two operands")
        rd = register_to_number(operands[0])
        imm = number(operands[1])
        if not -(1 << 19) <= imm < 1 << 20:
            raise ValueError("Upper immediate must fit 20 bits")
        word = (imm << 12) | (rd << 7) | INSTRUCTION_FORMATS["U"][opcode]
        return to_binary(word, 32)

=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
    def encode_r_type(self, opcode: str, operands: list) -> str:
        if len(operands) != 3:
            raise ValueError(f"R-type instruction {opcode} requires 3 operands")
        
        op, funct3, funct7 = INSTRUCTION_FORMATS["R"][opcode]
        rd = register_to_number(operands[0])
        rs1 = register_to_number(operands[1])
        rs2 = register_to_number(operands[2])
        
        return (f"{to_binary(funct7, 7)}"
                f"{to_binary(rs2, 5)}"
                f"{to_binary(rs1, 5)}"
                f"{to_binary(funct3, 3)}"
                f"{to_binary(rd, 5)}"
                f"{to_binary(op, 7)}")

    def encode_i_type(self, opcode: str, operands: list) -> str:
        op, funct3 = INSTRUCTION_FORMATS["I"][opcode]
        
<<<<<<< HEAD
        if opcode in LOAD_WIDTH or (opcode == "jalr" and len(operands) == 2):
            if len(operands) != 2:
                raise ValueError(f"Invalid offset(base) operand")
            match = re.fullmatch(r"([^()]+)\((\w+)\)", operands[1])
            if not match:
                raise ValueError(f"Invalid offset(base) operand")
            imm = number(match.group(1))
=======
        if opcode == "lw":
            if len(operands) != 2:
                raise ValueError(f"Invalid lw instruction format")
            match = re.fullmatch(r"(-?\d+)\((\w+)\)", operands[1])
            if not match:
                raise ValueError(f"Invalid lw instruction format")
            imm = int(match.group(1))
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            rs1 = register_to_number(match.group(2))
            rd = register_to_number(operands[0])
        else:
            if len(operands) != 3:
                raise ValueError(f"I-type instruction {opcode} requires 3 operands")
            rd = register_to_number(operands[0])
            rs1 = register_to_number(operands[1])
<<<<<<< HEAD
            imm = number(operands[2])
=======
            imm = int(operands[2])
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef

        if not -2048 <= imm <= 2047:
            raise ValueError(f"Immediate value out of range for I-type instruction")

        return (f"{to_binary(imm, 12)}"
                f"{to_binary(rs1, 5)}"
                f"{to_binary(funct3, 3)}"
                f"{to_binary(rd, 5)}"
                f"{to_binary(op, 7)}")

    def encode_s_type(self, opcode: str, operands: list) -> str:
        op, funct3 = INSTRUCTION_FORMATS["S"][opcode]
        
        if len(operands) != 2:
            raise ValueError(f"S-type instruction {opcode} requires 2 operands")
            
        rs2 = register_to_number(operands[0])
<<<<<<< HEAD
        match = re.fullmatch(r"([^()]+)\((\w+)\)", operands[1])
        if not match:
            raise ValueError(f"Invalid memory access format")
            
        imm = number(match.group(1))
=======
        match = re.fullmatch(r"(-?\d+)\((\w+)\)", operands[1])
        if not match:
            raise ValueError(f"Invalid memory access format")
            
        imm = int(match.group(1))
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        rs1 = register_to_number(match.group(2))
        
        if not -2048 <= imm <= 2047:
            raise ValueError(f"Immediate value out of range for S-type instruction")

        imm_11_5 = to_binary(imm >> 5, 7)
        imm_4_0 = to_binary(imm, 5)

        return (f"{imm_11_5}"
                f"{to_binary(rs2, 5)}"
                f"{to_binary(rs1, 5)}"
                f"{to_binary(funct3, 3)}"
                f"{imm_4_0}"
                f"{to_binary(op, 7)}")

    def encode_b_type(self, opcode: str, operands: list) -> str:
        if len(operands) != 3:
            raise ValueError(f"B-type instruction {opcode} requires 3 operands")
            
        op, funct3 = INSTRUCTION_FORMATS["B"][opcode]
        rs1 = register_to_number(operands[0])
        rs2 = register_to_number(operands[1])
        
        if operands[2] in self.symbol_table:
            offset = self.symbol_table[operands[2]] - self.program_counter
        else:
            offset = self.numeric_offset(operands[2])
            
        if offset % 2 != 0:
            raise ValueError(f"Branch offset must be even")
            
        imm = offset >> 1
        
        if not -4096 <= offset <= 4095:
            raise ValueError(f"Branch offset out of range")

        imm_12 = to_binary((imm >> 11) & 1, 1)
        imm_11 = to_binary((imm >> 10) & 1, 1)
        imm_10_5 = to_binary((imm >> 4) & 0x3F, 6)
        imm_4_1 = to_binary((imm >> 0) & 0xF, 4)

        return (f"{imm_12}"
                f"{imm_10_5}"
                f"{to_binary(rs2, 5)}"
                f"{to_binary(rs1, 5)}"
                f"{to_binary(funct3, 3)}"
                f"{imm_4_1}"
                f"{imm_11}"
                f"{to_binary(op, 7)}")

    def encode_j_type(self, opcode: str, operands: list) -> str:
        if len(operands) != 2:
            raise ValueError(f"J-type instruction {opcode} requires 2 operands")
            
        op = INSTRUCTION_FORMATS["J"][opcode]
        rd = register_to_number(operands[0])
        
        if operands[1] in self.symbol_table:
            offset = self.symbol_table[operands[1]] - self.program_counter
        else:
            offset = self.numeric_offset(operands[1])
            
        if offset % 2 != 0:
            raise ValueError(f"Jump offset must be even")
            
        imm = offset >> 1
        
        if not -1048576 <= offset <= 1048575:
            raise ValueError(f"Jump offset out of range")

        imm_20 = to_binary((imm >> 19) & 1, 1)
        imm_19_12 = to_binary((imm >> 11) & 0xFF, 8)
        imm_11 = to_binary((imm >> 10) & 1, 1)
        imm_10_1 = to_binary((imm >> 0) & 0x3FF, 10)

        return (f"{imm_20}"
                f"{imm_10_1}"
                f"{imm_11}"
                f"{imm_19_12}"
                f"{to_binary(rd, 5)}"
                f"{to_binary(op, 7)}")

    @staticmethod
    def numeric_offset(token: str) -> int:
        try:
<<<<<<< HEAD
            return number(token)
=======
            return int(token)
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        except ValueError as exc:
            raise ValueError(f"Undefined label or invalid offset: {token}") from exc

    def assemble_lines(self, source: Iterable[str]) -> list[str]:
        """Resolve all labels before encoding any instruction."""
        self.symbol_table.clear()
        self.program_counter = 0
        instructions = []
        for number, raw in enumerate(source, 1):
            line = raw.partition("#")[0].strip()
            label, colon, rest = line.partition(":")
            if colon:
                label = label.strip()
                if not re.fullmatch(r"[A-Za-z_.$][\w.$]*", label):
                    raise ValueError(f"Error on line {number}: invalid label {label!r}")
                if label in self.symbol_table:
                    raise ValueError(f"Error on line {number}: duplicate label {label}")
                self.symbol_table[label] = self.program_counter
                line = rest.strip()
            if line:
<<<<<<< HEAD
                try:
                    expanded = expand(line)
                except ValueError as exc:
                    raise ValueError(f"Error on line {number}: {exc}") from exc
                for instruction in expanded:
                    instructions.append((number, instruction))
                    self.program_counter += 4

        self.source_lines = [number for number, _ in instructions]
=======
                instructions.append((number, line))
                self.program_counter += 4
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef

        self.program_counter = 0
        words = []
        for self.line_number, line in instructions:
            words.append(self.process_line(line))
            self.program_counter += 4
        return words

    def assemble(self, input_file: str, output_file: str) -> None:
        with open(input_file, encoding="utf-8") as source:
            words = self.assemble_lines(source)
        with open(output_file, "w", encoding="utf-8") as output:
            output.writelines(word + "\n" for word in words)


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 Assembler.py <input_file> <output_file>")
        sys.exit(1)
    
    try:
        assembler = Assembler()
        assembler.assemble(sys.argv[1], sys.argv[2])
    except (ValueError, OSError) as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
