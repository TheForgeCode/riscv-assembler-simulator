"""Shared manual decoder for the assembler's instruction subset."""

from dataclasses import dataclass
from pathlib import Path
import re

<<<<<<< HEAD
from Assembler import INSTRUCTION_FORMATS, LOAD_WIDTH
=======
from Assembler import INSTRUCTION_FORMATS
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef

MASK = 0xFFFFFFFF


def u32(value: int) -> int:
    return value & MASK


def signed(value: int, width: int = 32) -> int:
    sign = 1 << (width - 1)
    return (value ^ sign) - sign


@dataclass(frozen=True)
class Instruction:
    name: str
    form: str
    rd: int
    rs1: int
    rs2: int
    imm: int

    def assembly(self) -> str:
        if self.form == "R":
            operands = f"x{self.rd}, x{self.rs1}, x{self.rs2}"
<<<<<<< HEAD
        elif self.name in LOAD_WIDTH:
=======
        elif self.name == "lw":
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            operands = f"x{self.rd}, {self.imm}(x{self.rs1})"
        elif self.form == "S":
            operands = f"x{self.rs2}, {self.imm}(x{self.rs1})"
        elif self.form == "B":
            operands = f"x{self.rs1}, x{self.rs2}, {self.imm}"
<<<<<<< HEAD
        elif self.form in ("J", "U"):
=======
        elif self.form == "J":
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            operands = f"x{self.rd}, {self.imm}"
        else:
            operands = f"x{self.rd}, x{self.rs1}, {self.imm}"
        return f"{self.name} {operands}"


DECODINGS = {}
FORMS = {}
for form, instructions in INSTRUCTION_FORMATS.items():
    for name, fields in instructions.items():
<<<<<<< HEAD
        key = (fields,) if form in ("J", "U") else fields
        DECODINGS[key] = name
        FORMS[key[0]] = "I" if form == "Shift" else form
=======
        key = (fields,) if form == "J" else fields
        DECODINGS[key] = name
        FORMS[key[0]] = form
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef


def decode(word: int) -> Instruction:
    if not 0 <= word <= MASK:
        raise ValueError("Expected a 32-bit word")
    opcode = word & 0x7F
    rd = (word >> 7) & 31
    funct3 = (word >> 12) & 7
    rs1 = (word >> 15) & 31
    rs2 = (word >> 20) & 31
    funct7 = word >> 25
    form = FORMS.get(opcode)
    key = (opcode, funct3)
    imm = 0
    if form == "R":
        key += (funct7,)
    elif form == "I":
<<<<<<< HEAD
        if opcode == 0x13 and funct3 in (1, 5):
            key += (funct7,)
            imm = rs2
        else:
            imm = signed(word >> 20, 12)
=======
        imm = signed(word >> 20, 12)
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
    elif form == "S":
        imm = signed((funct7 << 5) | rd, 12)
    elif form == "B":
        imm = signed(((word >> 31) << 12) | ((rd & 1) << 11)
                     | ((funct7 & 63) << 5) | (rd & 30), 13)
<<<<<<< HEAD
    elif form == "U":
        key = (opcode,)
        imm = word >> 12
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
    elif form == "J":
        key = (opcode,)
        imm = signed(((word >> 31) << 20) | (word & 0xFF000)
                     | (((word >> 20) & 1) << 11) | ((word >> 20) & 0x7FE), 21)
    name = DECODINGS.get(key)
    if name is None:
        raise ValueError(f"Unsupported instruction 0x{word:08X}")
    return Instruction(name, form, rd, rs1, rs2, imm)


def load_words(path: str) -> tuple[int, ...]:
    words = []
    for number, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if re.fullmatch(r"(?:0b)?[01]{32}", line):
            words.append(int(line, 2))
        elif re.fullmatch(r"(?:0[xX][0-9a-fA-F]{1,8}|[0-9a-fA-F]{8})", line):
            words.append(int(line, 16))
        else:
            raise ValueError(f"Line {number}: expected 32 binary digits or a hexadecimal word")
    return tuple(words)


def listing(words: tuple[int, ...]) -> list[str]:
    rows = []
    for index, word in enumerate(words):
        try:
            assembly = decode(word).assembly()
        except ValueError as exc:
            assembly = f"<{exc}>"
        rows.append(f"0x{index * 4:08X}  0x{word:08X}  {assembly}")
    return rows
