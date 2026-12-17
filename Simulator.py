"""Instruction-level simulator and batch trace writer."""

import argparse
<<<<<<< HEAD
from collections import Counter, deque
=======
from collections import Counter
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
from dataclasses import dataclass
from operator import add, and_, eq, ge, lt, ne, or_, sub, xor
from pathlib import Path
import sys

<<<<<<< HEAD
from Assembler import LOAD_WIDTH, STORE_WIDTH
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
from isa import decode, load_words, signed, u32

DUMP_START = 0x10000
DUMP_END = 0x10080
DEFAULT_LIMIT = 100_000

BINARY_OPERATIONS = {
<<<<<<< HEAD
    "add": add, "sub": sub, "and": and_, "or": or_, "xor": xor, "ori": or_, "xori": xor, "andi": and_,
=======
    "add": add, "sub": sub, "and": and_, "or": or_, "xor": xor,
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
}
BRANCH_CONDITIONS = {
    "beq": eq, "bne": ne, "blt": lt, "bge": ge, "bltu": lt, "bgeu": ge,
}
CATEGORIES = {
<<<<<<< HEAD
    "Arithmetic": ("add", "sub", "addi", "lui", "auipc"),
    "Logical": ("and", "or", "xor", "andi", "ori", "xori"),
    "Comparison": ("slt", "sltu", "slti", "sltiu"),
    "Shift": ("sll", "srl", "sra", "slli", "srli", "srai"),
    "Load": tuple(LOAD_WIDTH),
    "Store": tuple(STORE_WIDTH),
=======
    "Arithmetic": ("add", "sub", "addi"),
    "Logical": ("and", "or", "xor"),
    "Comparison": ("slt",),
    "Shift": ("srl",),
    "Load": ("lw",),
    "Store": ("sw",),
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
    "Branch": tuple(BRANCH_CONDITIONS),
    "Jump": ("jal", "jalr"),
}


def int_to_32bit_bin(value: int) -> str:
    return f"0b{u32(value):032b}"


@dataclass
class Step:
    address: int
    word: int
    assembly: str
    register: tuple[int, int, int] | None = None
    memory: tuple[int, int, int] | None = None
<<<<<<< HEAD
    details: dict | None = None


class Simulator:
    def __init__(self, words, *, standard: bool = False, limit: int = DEFAULT_LIMIT, history: int = 0):
=======


class Simulator:
    def __init__(self, words, *, standard: bool = False, limit: int = DEFAULT_LIMIT):
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        if limit <= 0:
            raise ValueError("Instruction limit must be positive")
        self.words = tuple(words)
        self.standard = standard
        self.limit = limit
<<<<<<< HEAD
        self.history = deque(maxlen=history)
        self.reset()

    def reset(self) -> None:
        self.history.clear()
=======
        self.reset()

    def reset(self) -> None:
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        self.pc = 0
        self.regs = [0] * 32
        if not self.standard:
            self.regs[2] = 380
        self.mem = {}
        self.frequency = Counter()
        self.addresses = set()
        self.total = 0
        self.taken = 0
<<<<<<< HEAD
        self.writes = 0
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        self.last_error = ""
        self.status = "ready" if self.words else "completed"

    def loaded(self, address: int) -> bool:
        return 0 <= address < len(self.words) * 4 and address % 4 == 0

    @staticmethod
<<<<<<< HEAD
    def check_memory(address, width=4):
        if not 0 <= address <= 0xFFFFFFFF or address % width:
            raise ValueError(f"Invalid word address {address:#x}" if width == 4
                             else f"Invalid {width}-byte address {address:#x}")

    def read_memory(self, address, width=4):
        self.check_memory(address, width)
        # The aligned backing word packs four bytes in little-endian order.
        shift = (address % 4) * 8
        return (self.mem.get(address & ~3, 0) >> shift) & ((1 << (width * 8)) - 1)

    def write_memory(self, address, value, width=4):
        self.check_memory(address, width)
        base = address & ~3
        shift = (address % 4) * 8
        mask = ((1 << (width * 8)) - 1) << shift
        self.mem[base] = (self.mem.get(base, 0) & ~mask) | ((value << shift) & mask)

    def back(self):
        """Undo one instruction or fault without copying the whole memory table."""
        if not self.history:
            return False
        (self.pc, self.status, self.last_error, registers, self.total, self.taken,
         self.writes, name, old_count, visited, address, old_word) = self.history.pop()
        self.regs[:] = registers
        if name is not None and old_count:
            self.frequency[name] = old_count
        elif name is not None:
            self.frequency.pop(name, None)
        if not visited:
            self.addresses.discard(self.pc)
        if address is not None:
            if old_word is None:
                self.mem.pop(address, None)
            else:
                self.mem[address] = old_word
        return True
=======
    def check_memory(address: int) -> None:
        if not 0 <= address <= 0xFFFFFFFF or address % 4:
            raise ValueError(f"Invalid word address {address:#x}")

    def read_memory(self, address: int) -> int:
        self.check_memory(address)
        return self.mem.get(address, 0)
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef

    def step(self) -> Step | None:
        """Commit one successful instruction, or record the reason execution stopped."""
        if self.status != "ready":
            return None
        address = self.pc
<<<<<<< HEAD
        before = (address, self.status, self.last_error, self.regs[:], self.total,
                  self.taken, self.writes) if self.history.maxlen else None
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
        try:
            if not self.loaded(address):
                raise ValueError("Instruction address outside loaded program")
            word = self.words[address // 4]
            ins = decode(word)
            left, right = self.regs[ins.rs1], self.regs[ins.rs2]
<<<<<<< HEAD
            original_left, original_right = left, right
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            name, imm = ins.name, ins.imm
            next_pc = u32(address + 4)
            value = None
            store = None
            taken = False
            halt = False

<<<<<<< HEAD
            access = None
            if name in BINARY_OPERATIONS:
                operand = imm if ins.form == "I" else right
                value = BINARY_OPERATIONS[name](left, operand)
            elif name in ("slt", "sltu", "slti", "sltiu"):
                operand = u32(imm) if ins.form == "I" else right
                if name in ("slt", "slti"):
                    value = int(signed(left) < signed(operand))
                else:
                    value = int(left < operand)
            elif name in CATEGORIES["Shift"]:
                amount = (imm if ins.form == "I" else right) & 31
                if name in ("sll", "slli"):
                    value = left << amount
                elif name in ("sra", "srai"):
                    value = signed(left) >> amount
                else:
                    value = left >> amount
            elif name == "addi":
                value = left + imm
            elif name in ("lui", "auipc"):
                value = (imm << 12) + (address if name == "auipc" else 0)
            elif name in LOAD_WIDTH:
                width = LOAD_WIDTH[name]
                target = u32(left + imm)
                raw = self.read_memory(target, width)
                access = {"kind": "read", "address": target, "width": width, "value": raw}
                value = signed(raw, width * 8) if name in ("lb", "lh") else raw
            elif name in STORE_WIDTH:
                width = STORE_WIDTH[name]
                target = u32(left + imm)
                previous = self.read_memory(target, width)
                stored = right & ((1 << (width * 8)) - 1)
                store = (target, previous, stored)
                access = {"kind": "write", "address": target, "width": width,
                          "value": stored, "previous": previous}
=======
            if name in BINARY_OPERATIONS:
                value = BINARY_OPERATIONS[name](left, right)
            elif name == "slt":
                value = int(signed(left) < signed(right))
            elif name == "srl":
                value = left >> (right & 31)
            elif name == "addi":
                value = left + imm
            elif name == "lw":
                value = self.read_memory(u32(left + imm))
            elif name == "sw":
                target = u32(left + imm)
                store = (target, self.read_memory(target), right)
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            elif name in BRANCH_CONDITIONS:
                if name in ("blt", "bge"):
                    left, right = signed(left), signed(right)
                taken = BRANCH_CONDITIONS[name](left, right)
                if taken:
                    halt = imm == 0 and not self.standard
                    next_pc = u32(address + imm)
            elif name in ("jal", "jalr"):
                value = next_pc
                next_pc = u32(address + imm) if name == "jal" else u32(left + imm) & ~1

            if next_pc % 4:
                raise ValueError(f"Misaligned instruction target 0x{next_pc:08X}")

<<<<<<< HEAD
            if before:
                base = store[0] & ~3 if store else None
                self.history.append((*before, name, self.frequency[name],
                                     address in self.addresses, base, self.mem.get(base)))
            change = None
            if not halt:
                if value is not None and ins.rd:
                    self.writes += 1
=======
            change = None
            if not halt:
                if value is not None and ins.rd:
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
                    previous = self.regs[ins.rd]
                    self.regs[ins.rd] = u32(value)
                    if previous != self.regs[ins.rd]:
                        change = (ins.rd, previous, self.regs[ins.rd])
                if store is not None:
<<<<<<< HEAD
                    self.write_memory(store[0], store[2], access["width"])
=======
                    self.mem[store[0]] = store[2]
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
                self.frequency[name] += 1
                self.total += 1
                self.addresses.add(address)
                self.taken += taken

            self.pc = next_pc
            if halt:
                self.status = "legacy halt"
            elif self.pc == len(self.words) * 4 and not (taken or name in ("jal", "jalr")):
                self.status = "completed"
            elif not self.loaded(self.pc):
                self.status = "error"
                self.last_error = f"Instruction address outside loaded program: 0x{self.pc:08X}"
            elif self.total >= self.limit:
                self.status = "instruction limit"
<<<<<<< HEAD
            sources = []
            if ins.form in ("R", "I", "B", "S"):
                sources.append([ins.rs1, before[3][ins.rs1] if before else original_left])
            if ins.form in ("R", "B", "S"):
                sources.append([ins.rs2, original_right])
            details = {"name": name, "form": ins.form, "next_pc": next_pc,
                       "sources": sources, "immediate": imm if ins.form != "R" else None,
                       "result": u32(value) if value is not None else None,
                       "destination": ins.rd if value is not None else None,
                       "branch": taken if ins.form == "B" else None, "access": access}
            return Step(address, word, ins.assembly(), change, store, details)
        except ValueError as exc:
            if before:
                self.history.append((*before, None, 0, address in self.addresses, None, None))
=======
            return Step(address, word, ins.assembly(), change, store)
        except ValueError as exc:
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            self.status = "error"
            self.last_error = f"PC 0x{address:08X}: {exc}"
            return None

    def summary(self, status: str | None = None) -> str:
        branches = sum(self.frequency[name] for name in CATEGORIES["Branch"])
        jumps = sum(self.frequency[name] for name in CATEGORIES["Jump"])
        taken_pct = 100 * self.taken / branches if branches else 0
        rows = [
            f"Status: {status or self.status}",
            f"PC: initial 0x00000000, current 0x{self.pc:08X}",
            f"Instructions: {len(self.words)} static, {self.total} executed, "
            f"{len(self.addresses)} unique addresses",
<<<<<<< HEAD
            f"Memory: {sum(self.frequency[n] for n in LOAD_WIDTH)} reads, "
            f"{sum(self.frequency[n] for n in STORE_WIDTH)} writes",
            f"Register writes: {self.writes}",
=======
            f"Memory: {self.frequency['lw']} reads, {self.frequency['sw']} writes",
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            f"Branches: {branches}, {self.taken} taken, {branches - self.taken} not taken "
            f"({taken_pct:.1f}% taken)",
            f"Jumps: {jumps}",
            "Mnemonic counts:",
        ]
        rows.extend(f"  {name:<5} {count}" for name, count in
                    sorted(self.frequency.items(), key=lambda pair: (-pair[1], pair[0])))
        rows.append("Categories:")
        for category, names in CATEGORIES.items():
            count = sum(self.frequency[name] for name in names)
            percent = 100 * count / self.total if self.total else 0
            rows.append(f"  {category:<12} {count:>5} ({percent:.1f}%)")
        return "\n".join(rows)


def write_trace(sim: Simulator, path: str) -> None:
    with Path(path).open("w", encoding="utf-8") as output:
        while sim.status == "ready":
            result = sim.step()
            if result is not None:
                row = [sim.pc, *sim.regs]
                output.write(" ".join(map(int_to_32bit_bin, row)) + "\n")
        for address in range(DUMP_START, DUMP_END, 4):
            output.write(f"0x{address:08X}:{int_to_32bit_bin(sim.read_memory(address))}\n")


def add_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--standard", action="store_true",
                        help="Start with zeroed registers and disable zero-offset branch halting")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT,
                        help="Maximum successfully executed instructions (default: %(default)s)")


def batch_run(args) -> int:
    sim = Simulator(load_words(args.input), standard=args.standard, limit=args.limit)
    write_trace(sim, args.output)
    if args.stats:
        print(sim.summary())
    print(f"{sim.status}. Trace saved to {args.output}")
    if sim.last_error:
        print(sim.last_error, file=sys.stderr)
    return 0 if sim.status in ("completed", "legacy halt") else 1


def add_batch_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("input", help="Text machine-code file")
    parser.add_argument("output", help="Trace path")
    parser.add_argument("--stats", action="store_true", help="Print execution statistics")
    add_options(parser)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_batch_arguments(parser)
    args = parser.parse_args()
    try:
        return batch_run(args)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
