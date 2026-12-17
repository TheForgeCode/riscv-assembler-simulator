"""Regression checks for the extended instruction set and browser adapter."""
import json
import unittest

from browser_bridge import dispatch
from Simulator import Simulator
from test_toolchain import ROOT, assemble, execute


class ExtensionTests(unittest.TestCase):
    def test_li_expansion_boundaries_and_labels(self):
        for value in (-2147483648, -2049, -2048, 2047, 2048, 2147483647, 4294967295):
            with self.subTest(value=value):
                sim = execute(Simulator(assemble(f"j load\nnop\nload: li a0,{value}"), standard=True))
                self.assertEqual((sim.regs[10], sim.status), (value & 0xFFFFFFFF, "completed"))
        for source in ("li a0,0x100000000", "srai a0,a1,32", "lui a0,1048576", "li a0,,3"):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "line 1"):
                assemble(source)

    def test_extended_execution(self):
        cases = {
            "sll a0,t0,t1": 384, "sra a0,t0,t1": 0xFF000000,
            "sltu a0,t0,t1": 0, "slli a0,t0,2": 12, "srli a0,t0,31": 1,
            "srai a0,t0,31": 0xFFFFFFFF, "slti a0,t0,0": 1, "sltiu a0,t0,-1": 1,
            "andi a0,t0,7": 3, "ori a0,t0,4": 0x80000007,
            "xori a0,t0,-1": 0x7FFFFFFC, "lui a0,0x34567": 0x34567000,
            "auipc a0,1": 0x1004,
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                sim = Simulator(assemble("nop\n" + source), standard=True)
                sim.regs[5:7] = [0x80000003, 7]
                self.assertEqual(execute(sim).regs[10], expected)

    def test_partial_stores_and_alignment(self):
        sim = execute(Simulator(assemble(
            "li t0,0x12345678\nsw t0,0(zero)\nli t0,0x80\nsb t0,1(zero)\n"
            "li t0,0xABCD\nsh t0,2(zero)\nlw a0,0(zero)\nlh a1,2(zero)\nlbu a2,1(zero)"
        ), standard=True))
        self.assertEqual(sim.regs[10:13], [0xABCD8078, 0xFFFFABCD, 128])
        self.assertEqual([sim.read_memory(i, 1) for i in range(4)], [0x78, 0x80, 0xCD, 0xAB])
        bad = execute(Simulator(assemble("sh t0,1(zero)"), standard=True))
        self.assertEqual((bad.status, bad.pc, bad.mem), ("error", 0, {}))

    def test_back_restores_partial_write_frequency_and_fault(self):
        sim = Simulator(assemble("li t0,3\nsb t0,1(zero)\nlh a0,1(zero)"),
                        standard=True, history=8)
        sim.write_memory(0, 0x12345678)
        execute(sim)
        self.assertEqual((sim.status, sim.mem[0]), ("error", 0x12340378))
        sim.back()
        self.assertEqual((sim.status, sim.pc, sim.last_error), ("ready", 8, ""))
        sim.back()
        self.assertEqual((sim.pc, sim.total, dict(sim.frequency), sim.mem[0]),
                         (4, 1, {"addi": 1}, 0x12345678))
        sim.back()
        self.assertEqual((sim.regs[5], sim.total, sim.writes, sim.addresses), (0, 0, 0, set()))
        self.assertFalse(sim.back())

    def test_bounded_history_and_repeated_address(self):
        sim = Simulator(assemble("beq zero,zero,0"), standard=True, history=2, limit=3)
        execute(sim)
        self.assertEqual((sim.status, len(sim.history)), ("instruction limit", 2))
        self.assertTrue(sim.back())
        self.assertTrue(sim.back())
        self.assertFalse(sim.back())
        self.assertEqual((sim.status, sim.total, sim.taken, sim.addresses), ("ready", 1, 1, {0}))

    def test_all_browser_examples(self):
        cases = {
            "datapath": ({10: 12, 11: 12}, {32: 12}),
            "fibonacci": ({10: 55}, {}),
            "bytes": ({10: 128, 11: 0xFFFFFF80, 12: 0x1234}, {0: 0x12345680}),
            "loop": ({6: 3, 7: 3}, {0x10000: 3}),
            "call": ({1: 8, 5: 8, 6: 8}, {}),
            "logic": ({10: 1, 11: 536870911}, {}),
            "input": ({3: 15}, {0: 15}),
        }
        for name, (registers, memory) in cases.items():
            with self.subTest(name=name):
                source = (ROOT / "examples" / (name + ".asm")).read_text()
                sim = execute(Simulator(assemble(source), standard=name != "input"))
                self.assertEqual(sim.status, "legacy halt" if name == "input" else "completed")
                self.assertEqual({register: sim.regs[register] for register in registers}, registers)
                self.assertEqual(sim.mem, memory)

    def test_browser_adapter_and_event(self):
        def send(command, **payload):
            return json.loads(dispatch(json.dumps({"command": command, **payload})))

        result = send("assemble", source="li t0,0x12345678\nsb t0,1(zero)",
                      limit=10, legacy=False)
        self.assertEqual([item["line"] for item in result["listing"]], [1, 1, 2])
        send("seed", value=0xFFFFFFFF)
        send("step")
        send("step")
        result = send("step")
        self.assertEqual(result["memory"][0], 0xFFFF78FF)
        self.assertEqual(result["event"]["details"]["access"],
                         {"kind": "write", "address": 1, "width": 1, "value": 0x78, "previous": 255})
        self.assertEqual(send("back")["memory"][0], 0xFFFFFFFF)
        self.assertEqual(send("decode", word="0x007302b3")["assembly"], "add x5, x6, x7")
