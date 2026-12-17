"""Terminal debugger over the simulator's live state."""

import cmd

from Assembler import register_to_number
from isa import decode, listing
from Simulator import Simulator


def number(token: str) -> int:
    return int(token, 16) if token.lower().startswith("0x") else int(token, 10)


class Debugger(cmd.Cmd):
    intro = "RISC-V debugger. Type help for commands."
    prompt = "riscv> "

    def __init__(self, sim: Simulator, **kwargs):
        super().__init__(**kwargs)
        self.sim = sim
        self.breakpoints: set[int] = set()
        self.paused_at = None
        if "stdin" in kwargs:
            self.use_rawinput = False

    def show(self, message: str) -> None:
        print(message, file=self.stdout)

    def onecmd(self, line: str):
        try:
            return super().onecmd(line)
        except ValueError as exc:
            self.show(f"Error: {exc}")

    def emptyline(self):
        pass

    def no_args(self, arg: str) -> None:
        if arg:
            raise ValueError("This command takes no arguments")

    def describe(self) -> None:
        sim = self.sim
        self.show(f"{sim.last_error or sim.status}; PC 0x{sim.pc:08X}")

    def run(self, count: int | None, *, verbose: bool) -> None:
        sim = self.sim
        # Explicit stepping can always execute the current instruction.
        skip = verbose or self.paused_at == sim.pc
        self.paused_at = None
        steps = 0
        while sim.status == "ready" and (count is None or steps < count):
            if sim.pc in self.breakpoints and not skip:
                self.paused_at = sim.pc
                self.show(f"Breakpoint at 0x{sim.pc:08X}")
                return
            skip = False
            result = sim.step()
            steps += 1
            if verbose and result:
                action = "Halt marker" if sim.status == "legacy halt" else "Executed"
                self.show(f"{action} at 0x{result.address:08X}: "
                          f"0x{result.word:08X}  {result.assembly}")
                if result.register:
                    index, before, after = result.register
                    self.show(f"  x{index}: 0x{before:08X} -> 0x{after:08X}")
                if result.memory:
                    address, before, after = result.memory
                    self.show(f"  [0x{address:08X}]: 0x{before:08X} -> 0x{after:08X}")
        self.describe()

    def do_step(self, arg: str):
        """step [N]: Execute up to N instructions. Default: one."""
        count = number(arg) if arg else 1
        if count <= 0:
            raise ValueError("Step count must be positive")
        self.run(count, verbose=True)

    do_s = do_step

<<<<<<< HEAD
    def do_back(self, arg: str):
        """back: Restore the state before the last instruction or fault."""
        self.no_args(arg)
        if not self.sim.back():
            self.show("No earlier state available")
            return
        self.paused_at = None
        self.describe()

=======
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
    def do_continue(self, arg: str):
        """continue: Run until a breakpoint or simulator stop."""
        self.no_args(arg)
        self.run(None, verbose=False)

    do_c = do_continue

    def do_registers(self, arg: str):
        """registers: Display all 32 registers."""
        self.no_args(arg)
        for start in range(0, 32, 4):
            self.show("  ".join(f"x{i:02d}=0x{self.sim.regs[i]:08X}"
                                for i in range(start, start + 4)))

    do_regs = do_registers

    def do_register(self, arg: str):
        """register NAME: Show a register by x-number or ABI alias."""
        index = register_to_number(arg)
        self.show(f"x{index}=0x{self.sim.regs[index]:08X}")

    def do_memory(self, arg: str):
        """memory ADDRESS [COUNT]: Display up to 256 consecutive 4-byte words."""
        parts = arg.split()
        if len(parts) not in (1, 2):
            raise ValueError("Usage: memory ADDRESS [COUNT]")
        address = number(parts[0])
        count = number(parts[1]) if len(parts) == 2 else 1
        if not 1 <= count <= 256:
            raise ValueError("Count must be 1–256 words")
        self.sim.check_memory(address)
        self.sim.check_memory(address + (count - 1) * 4)
        for location in range(address, address + count * 4, 4):
            self.show(f"0x{location:08X}: 0x{self.sim.read_memory(location):08X}")

    def do_pc(self, arg: str):
        """pc: Display the current program counter."""
        self.no_args(arg)
        self.show(f"PC: 0x{self.sim.pc:08X}")

    def do_instruction(self, arg: str):
        """instruction: Decode the word at the current PC."""
        self.no_args(arg)
        if not self.sim.loaded(self.sim.pc):
            self.show("No instruction at the current PC")
            return
        word = self.sim.words[self.sim.pc // 4]
        self.show(f"0x{self.sim.pc:08X}  0x{word:08X}  {decode(word).assembly()}")

    do_inst = do_instruction

    def do_disassemble(self, arg: str):
        """disassemble: List the loaded program."""
        self.no_args(arg)
        for row in listing(self.sim.words):
            self.show(row)

    def do_break(self, arg: str):
        """break ADDRESS: Pause before executing the loaded instruction at ADDRESS."""
        address = number(arg)
        if not self.sim.loaded(address):
            raise ValueError("Breakpoint must identify an aligned, loaded instruction")
        self.breakpoints.add(address)
        self.show(f"Breakpoint set at 0x{address:08X}")

    def do_breakpoints(self, arg: str):
        """breakpoints: List all active breakpoint addresses."""
        self.no_args(arg)
        self.show(", ".join(f"0x{address:08X}" for address in sorted(self.breakpoints))
                  or "No breakpoints")

    def do_delete(self, arg: str):
        """delete ADDRESS: Remove one breakpoint."""
        address = number(arg)
        if address not in self.breakpoints:
            raise ValueError("No breakpoint at that address")
        self.breakpoints.remove(address)
        if self.paused_at == address:
            self.paused_at = None

    def do_clear(self, arg: str):
        """clear: Remove all breakpoints."""
        self.no_args(arg)
        self.breakpoints.clear()
        self.paused_at = None

    def do_reset(self, arg: str):
        """reset: Reset execution and statistics, retaining breakpoints."""
        self.no_args(arg)
        self.sim.reset()
        self.paused_at = None
        self.describe()

    def do_stats(self, arg: str):
        """stats: Show dynamic execution statistics."""
        self.no_args(arg)
        self.show(self.sim.summary("breakpoint" if self.paused_at is not None else None))

    def do_quit(self, arg: str):
        """quit: Exit the debugger."""
        self.no_args(arg)
        return True

    do_q = do_quit
    do_EOF = do_quit
