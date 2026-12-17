"""Offline specification-derived fixtures and end-to-end regression checks."""

import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from Assembler import Assembler, INSTRUCTION_FORMATS
from Simulator import Simulator
from debugger import Debugger
from isa import decode, load_words

ROOT = Path(__file__).resolve().parents[1]

# Hand-composed from ISA fields, independent of the encoders and decoder.
GOLDEN = {
    "add x5, x6, x7": 0x007302B3,
    "sub x5, x6, x7": 0x407302B3,
    "and x5, x6, x7": 0x007372B3,
    "or x5, x6, x7": 0x007362B3,
    "xor x5, x6, x7": 0x007342B3,
    "slt x5, x6, x7": 0x007322B3,
    "srl x5, x6, x7": 0x007352B3,
    "addi x5, x6, -1": 0xFFF30293,
    "lw x5, -4(x6)": 0xFFC32283,
    "jalr x5, x6, -1": 0xFFF302E7,
    "sw x7, -4(x6)": 0xFE732E23,
    "beq x6, x7, 8": 0x00730463,
    "bne x6, x7, 8": 0x00731463,
    "blt x6, x7, 8": 0x00734463,
    "bge x6, x7, 8": 0x00735463,
    "bltu x6, x7, 8": 0x00736463,
    "bgeu x6, x7, 8": 0x00737463,
    "jal x5, -4": 0xFFDFF2EF,
<<<<<<< HEAD
    "sll x5, x6, x7": 0x007312B3,
    "sltu x5, x6, x7": 0x007332B3,
    "sra x5, x6, x7": 0x407352B3,
    "slli x5, x6, 31": 0x01F31293,
    "srli x5, x6, 31": 0x01F35293,
    "srai x5, x6, 31": 0x41F35293,
    "slti x5, x6, -1": 0xFFF32293,
    "sltiu x5, x6, -1": 0xFFF33293,
    "xori x5, x6, -1": 0xFFF34293,
    "ori x5, x6, -1": 0xFFF36293,
    "andi x5, x6, -1": 0xFFF37293,
    "lb x5, -4(x6)": 0xFFC30283,
    "lh x5, -4(x6)": 0xFFC31283,
    "lbu x5, -4(x6)": 0xFFC34283,
    "lhu x5, -4(x6)": 0xFFC35283,
    "sb x7, -4(x6)": 0xFE730E23,
    "sh x7, -4(x6)": 0xFE731E23,
    "lui x5, 703710": 0xABCDE2B7,
    "auipc x5, 703710": 0xABCDE297,
=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
}


def assemble(source: str) -> tuple[int, ...]:
    return tuple(int(row, 2) for row in Assembler().assemble_lines(source.splitlines()))


def execute(sim: Simulator) -> Simulator:
    while sim.status == "ready":
        sim.step()
    return sim


class EncodingTests(unittest.TestCase):
    def test_each_mnemonic_has_independent_encoding_and_disassembly(self):
        expected = {name for group in INSTRUCTION_FORMATS.values() for name in group}
        self.assertEqual({line.split()[0] for line in GOLDEN}, expected)
        for assembly, word in GOLDEN.items():
            with self.subTest(assembly=assembly):
                self.assertEqual(Assembler().assemble_lines([assembly]), [f"{word:032b}"])
                self.assertEqual(decode(word).assembly(), assembly)
                self.assertEqual(assemble(decode(word).assembly()), (word,))

    def test_boundary_words_and_round_trip(self):
        fixtures = {
            "addi x31, x0, -2048": 0x80000F93,
            "addi x31, x0, 2047": 0x7FF00F93,
            "lw x0, 2047(x31)": 0x7FFFA003,
            "sw x31, -2048(x0)": 0x81F02023,
            "sw x31, 2047(x0)": 0x7FF02FA3,
            "beq x0, x0, -4096": 0x80000063,
            "beq x0, x0, 4094": 0x7E000FE3,
            "jal x0, -1048576": 0x8000006F,
            "jal x0, 1048574": 0x7FFFF06F,
        }
        for source, word in fixtures.items():
            with self.subTest(source=source):
                self.assertEqual(assemble(source), (word,))
                self.assertEqual(decode(word).assembly(), source)

    def test_labels_count_only_instructions_and_aliases(self):
        source = """start: beq zero, zero, end
        # comment: ignored
        addi t0, zero, 1
        end: # label without instruction
        jal ra, start
        """
        self.assertEqual(assemble(source), (0x00000463, 0x00100293, 0xFF9FF0EF))

    def test_invalid_source(self):
        invalid = [
            "a: add x0,x0,x0\na: add x0,x0,x0", "a!:",
            "jal x1, missing", "add x32,x1,x2", "mul x1,x2,x3",
            "add x1,x2", "add x1,,x2,x3", "lw x5,0(x1)junk", "addi x5,x1,abc",
            "lw x5,2048(x1)", "sw x5,-2049(x1)", "beq x0,x0,4096",
            "beq x0,x0,3", "jal x1,1048576", "jal x1,1",
        ]
        for source in invalid:
            with self.subTest(source=source), self.assertRaises(ValueError):
                assemble(source)

    def test_assembler_reset_and_output_preservation(self):
        assembler = Assembler()
        assembler.assemble_lines(["old: add x0,x0,x0"])
        with self.assertRaisesRegex(ValueError, "Undefined"):
            assembler.assemble_lines(["jal x1,old"])
        with tempfile.TemporaryDirectory() as folder:
            src, out = (Path(folder) / name for name in ("input", "output"))
            src.write_text("addi x1,x0,7\nbad")
            out.write_text("previous")
            with self.assertRaises(ValueError):
                assembler.assemble(src, out)
            self.assertEqual(out.read_text(), "previous")

    def test_invalid_encodings(self):
        for word in (0xFFFFFFFF, 0x02000033, 0x00001067, 0x00003023,
<<<<<<< HEAD
                     0x00002063, 0x00003003, 0x02001013, -1, 1 << 32):
=======
                     0x00002063, 0x00000003, -1, 1 << 32):
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            with self.subTest(word=word), self.assertRaises(ValueError):
                decode(word)

    def test_word_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words"
            path.write_text("0x007302B3\n007302b3\n00000000011100110000001010110011\n")
            self.assertEqual(load_words(path), (0x007302B3,) * 3)
            for malformed in ("0x100000000", "0x", "102", "0x12XZ", "1" * 33):
                path.write_text("\n" + malformed)
                with self.subTest(malformed=malformed), self.assertRaisesRegex(ValueError, "Line 2"):
                    load_words(path)


class ExecutionTests(unittest.TestCase):
    def test_arithmetic_and_logic(self):
        cases = [
            ("add", 0x7FFFFFFF, 1, 0x80000000),
            ("add", 0xFFFFFFFF, 1, 0),
            ("sub", 0x80000000, 1, 0x7FFFFFFF),
            ("sub", 0, 1, 0xFFFFFFFF),
            ("and", 0xAA, 0xCC, 0x88),
            ("or", 0xAA, 0xCC, 0xEE),
            ("xor", 0xAA, 0xCC, 0x66),
            ("slt", 0x80000000, 0x7FFFFFFF, 1),
            ("slt", 0x7FFFFFFF, 0x80000000, 0),
            ("srl", 0xFFFFFFFF, 33, 0x7FFFFFFF),
            ("srl", 0x80000000, 31, 1),
        ]
        for name, left, right, expected in cases:
            with self.subTest(name=name, left=left, right=right):
                sim = Simulator([GOLDEN[f"{name} x5, x6, x7"]])
                sim.regs[6:8] = [left, right]
                sim.step()
                self.assertEqual((sim.regs[5], sim.pc, sim.total), (expected, 4, 1))

    def test_immediate_zero_and_register_bounds(self):
        sim = execute(Simulator(assemble("addi x0,x0,-1\naddi x31,x0,-2048\naddi x31,x31,2047")))
        self.assertEqual((sim.regs[0], sim.regs[31], len(sim.regs)), (0, 0xFFFFFFFF, 32))

    def test_branch_directions_and_signedness(self):
        cases = {
            "beq": ((3, 3), (3, 4)), "bne": ((3, 4), (3, 3)),
            "blt": ((0xFFFFFFFF, 0), (0, 0xFFFFFFFF)),
            "bge": ((0, 0xFFFFFFFF), (0xFFFFFFFF, 0)),
            "bltu": ((0, 0xFFFFFFFF), (0xFFFFFFFF, 0)),
            "bgeu": ((0xFFFFFFFF, 0), (0, 0xFFFFFFFF)),
        }
        for name, (yes, no) in cases.items():
            for pair, taken in ((yes, 1), (no, 0)):
                with self.subTest(name=name, taken=taken):
                    sim = Simulator([GOLDEN[f"{name} x6, x7, 8"], 0x13, 0x13])
                    sim.regs[6:8] = pair
                    sim.step()
                    self.assertEqual((sim.pc, sim.taken, sim.total), (8 if taken else 4, taken, 1))

    def test_memory_and_wrapped_address(self):
        sim = execute(Simulator(assemble(
            "addi x6,x0,0\naddi x7,x0,-1\nsw x7,-4(x6)\nlw x5,-4(x6)\nlw x0,0(x6)"
        )))
        self.assertEqual((sim.regs[5], sim.regs[0], sim.mem), (0xFFFFFFFF, 0, {0xFFFFFFFC: 0xFFFFFFFF}))
        self.assertEqual((sim.frequency["lw"], sim.frequency["sw"]), (2, 1))

    def test_jumps_link_and_low_bit_clearing(self):
        sim = execute(Simulator(assemble(
            "jal x5, target\naddi x7,x0,9\nbeq x0,x0,0\n"
            "target: addi x6,x5,1\njalr x6,x6,0"
        )))
        self.assertEqual((sim.regs[5], sim.regs[6], sim.regs[7]), (4, 20, 9))
        self.assertEqual((sim.pc, sim.total, sim.status), (8, 4, "legacy halt"))

    def test_faults_do_not_change_state_or_count(self):
        for source in ("lw x0,1(x0)", "sw x0,2(x0)", "jal x5,2",
                       "jalr x5,x0,3", "beq x0,x0,2"):
            with self.subTest(source=source):
                sim = execute(Simulator(assemble(source)))
                self.assertEqual((sim.status, sim.pc, sim.total, sim.regs[5], sim.mem),
                                 ("error", 0, 0, 0, {}))
        sim = execute(Simulator([0xFFFFFFFF]))
        self.assertEqual((sim.status, sim.total), ("error", 0))

    def test_outside_program_target_reports_failed_fetch(self):
        sim = execute(Simulator(assemble("jal x5,8")))
        self.assertEqual((sim.status, sim.pc, sim.regs[5], sim.total), ("error", 8, 4, 1))

    def test_not_taken_misaligned_target_does_not_fault(self):
        self.assertEqual(execute(Simulator(assemble("bne x0,x0,2"))).status, "completed")

    def test_empty_limit_and_legacy_marker(self):
        empty = Simulator([])
        self.assertEqual((empty.status, empty.total, empty.pc), ("completed", 0, 0))
        self.assertIn("0.0% taken", empty.summary())
        words = assemble("beq x0,x0,0")
        legacy = execute(Simulator(words))
        standard = execute(Simulator(words, standard=True, limit=3))
        self.assertEqual((legacy.status, legacy.total, legacy.regs[2]), ("legacy halt", 0, 380))
        self.assertEqual((standard.status, standard.total, standard.taken, standard.regs[2]),
                         ("instruction limit", 3, 3, 0))
        self.assertEqual(execute(Simulator(assemble("bne x0,x0,0"))).total, 1)

    def test_loop_statistics(self):
        sim = execute(Simulator(assemble(
            "addi x5,x0,3\nloop: addi x5,x5,-1\nbne x5,x0,loop\nsw x5,8(x0)\nlw x6,8(x0)"
        )))
        self.assertEqual((sim.status, sim.pc, sim.total, len(sim.addresses)), ("completed", 20, 9, 5))
        self.assertEqual(dict(sim.frequency), {"addi": 4, "bne": 3, "sw": 1, "lw": 1})
        self.assertEqual((sim.taken, sim.mem, sim.regs[6]), (2, {8: 0}, 0))
        self.assertIn("66.7% taken", sim.summary())


class DebuggerTests(unittest.TestCase):
    def setUp(self):
        self.sim = Simulator(assemble("addi x5,x0,2\nloop: addi x5,x5,-1\nbne x5,x0,loop"))
        self.output = io.StringIO()
        self.debugger = Debugger(self.sim, stdout=self.output)

    def commands(self, *lines):
        for line in lines:
            self.debugger.onecmd(line)

    def test_multiple_breakpoints_continue_and_loop_reentry(self):
        self.commands("break 0x4", "break 8", "break 4", "breakpoints", "c")
        self.assertEqual((self.sim.pc, self.sim.total, self.sim.regs[5]), (4, 1, 2))
        self.assertIn("0x00000004, 0x00000008", self.output.getvalue())
        self.commands("c")
        self.assertEqual((self.sim.pc, self.sim.total, self.sim.regs[5]), (8, 2, 1))
        self.commands("delete 8", "c")
        self.assertEqual((self.sim.pc, self.sim.total), (4, 3))
        self.commands("c")
        self.assertEqual((self.sim.status, self.sim.total, self.sim.regs[5]), ("completed", 5, 0))

    def test_stepping_inspection_reset_and_clear(self):
        self.commands("break 0", "break 8", "step 3", "stats", "register t0", "regs",
                      "memory 0 2", "pc", "inst", "disassemble", "help")
        self.assertEqual((self.sim.pc, self.sim.total, self.sim.regs[5]), (8, 2, 1))
        self.assertIn("Status: breakpoint", self.output.getvalue())
        self.commands("s")
        self.assertEqual((self.sim.pc, self.sim.total), (4, 3))
        self.commands("reset")
        self.assertEqual((self.sim.pc, self.sim.total, self.sim.regs[5]), (0, 0, 0))
        self.assertEqual(self.debugger.breakpoints, {0, 8})
        self.commands("clear", "c")
        self.assertEqual((self.sim.status, self.debugger.breakpoints), ("completed", set()))

    def test_invalid_debugger_input_and_eof(self):
        self.commands("break 2", "break 12", "delete 4", "register x32", "memory -4",
                      "memory 0xFFFFFFFC 2", "step 0", "step abc", "invalid")
        self.assertEqual(self.output.getvalue().count("Error:"), 8)
        self.assertEqual(self.sim.total, 0)
        self.assertTrue(self.debugger.onecmd("EOF"))

    def test_halt_before_breakpoint(self):
        sim = Simulator(assemble("beq x0,x0,0\naddi x5,x0,3"))
        debugger = Debugger(sim, stdout=self.output)
        debugger.onecmd("break 4")
        debugger.onecmd("continue")
        debugger.onecmd("step")
        self.assertEqual((sim.pc, sim.status, sim.total), (0, "legacy halt", 0))


class CLITests(unittest.TestCase):
    def run_cli(self, *args, input_text=None):
        return subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, input=input_text,
                              capture_output=True, text=True, check=True, timeout=10).stdout

    def test_legacy_commands_and_current_golden_files(self):
        with tempfile.TemporaryDirectory() as folder:
            binary, trace = (Path(folder) / name for name in ("output.bin", "trace.txt"))
            self.run_cli("Assembler.py", "examples/input.asm", binary)
            self.run_cli("Simulator.py", binary, trace)
            self.assertEqual(binary.read_bytes(), (ROOT / "examples/output.bin").read_bytes())
            self.assertEqual(trace.read_bytes(), (ROOT / "examples/trace.txt").read_bytes())

    def test_documented_logic_and_call_examples(self):
        expected = {
            "logic.asm": (8, 32, {5: 0xFFFFFFFF, 6: 3, 7: 3, 8: 3, 9: 0,
                                   10: 1, 11: 0x1FFFFFFF, 12: 4}, 0),
            "call.asm": (6, 24, {1: 8, 5: 8, 6: 8}, 3),
        }
        for name, (total, pc, registers, jumps) in expected.items():
            with self.subTest(example=name):
                sim = execute(Simulator(assemble((ROOT / "examples" / name).read_text())))
                self.assertEqual((sim.status, sim.pc, sim.total, sim.mem), ("completed", pc, total, {}))
                self.assertEqual({reg: sim.regs[reg] for reg in registers}, registers)
                self.assertEqual(sim.frequency["jal"] + sim.frequency["jalr"], jumps)

    def test_unified_demo_pipeline(self):
        with tempfile.TemporaryDirectory() as folder:
            binary, trace = (Path(folder) / name for name in ("demo.bin", "demo.trace"))
            self.run_cli("main.py", "assemble", "examples/loop.asm", binary)
            self.assertIn("bne x5, x0, -8", self.run_cli("main.py", "disassemble", binary))
            batch = self.run_cli("main.py", "simulate", binary, trace, "--stats")
            self.assertIn("17 executed", batch)
            debug = self.run_cli("main.py", "debug", binary, input_text=(
                "step 2\nbreak 0x30\nc\nregister x6\nc\nmemory 0x10000\nstats\nq\n"
            ))
            for fragment in ("Breakpoint at 0x00000030", "x6=0x00000003",
                             "0x00010000: 0x00000003", "17 executed"):
                self.assertIn(fragment, debug)
