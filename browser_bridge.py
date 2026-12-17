"""JSON interface between the worker and the same Python engine used by the CLI."""
import json
import re
from dataclasses import asdict

from Assembler import Assembler, REGISTER_MAP
from Simulator import CATEGORIES, Simulator
from isa import decode

sim = None


def inspect_word(word):
    instruction = decode(word)
    return {"word": word, "form": instruction.form, "name": instruction.name,
            "immediate": instruction.imm, "assembly": instruction.assembly()}


def state(event=None, address=0):
    if sim is None:
        raise ValueError("Assemble a program first")
    return {
        "pc": sim.pc, "registers": sim.regs, "status": sim.status, "error": sim.last_error,
        "history": len(sim.history), "event": asdict(event) if event else None,
        "memory": [sim.read_memory(address + offset) for offset in range(0, 32, 4)],
        "memoryBase": address, "total": sim.total, "taken": sim.taken,
        "writes": sim.writes, "frequency": sim.frequency,
        "categories": {category: sum(sim.frequency[n] for n in names)
                       for category, names in CATEGORIES.items()},
    }


def dispatch(message):
    global sim
    request = json.loads(message)
    command = request["command"]
    address = request.get("address", 0)
    if address % 4 or not 0 <= address <= 0xFFFFFFE0:
        raise ValueError("Choose an aligned memory address from 0 through 0xFFFFFFE0")
    if command == "lesson":
        # Use a separate processor so a lesson never touches the open program.
        source = ["li t0,7", "li t1,5", "add a0,t0,t1"]
        words = [int(bits, 2) for bits in Assembler().assemble_lines(source)]
        demo = Simulator(words, standard=True)
        for _ in words:
            event = demo.step()
        return json.dumps(asdict(event))
    if command == "assemble":
        assembler = Assembler()
        source = request["source"]
        limit = request["limit"]
        if len(source) > 100_000:
            raise ValueError("Browser source is limited to 100,000 characters")
        if not 1 <= limit <= 100_000:
            raise ValueError("Instruction limit must be between 1 and 100,000")
        words = [int(bits, 2) for bits in assembler.assemble_lines(source.splitlines())]
        if not words:
            raise ValueError("Enter at least one instruction")
        listing = [inspect_word(word) | {"line": line} for word, line in zip(words, assembler.source_lines)]
        sim = Simulator(words, standard=not request["legacy"], limit=limit, history=512)
        aliases = [name for name in REGISTER_MAP if not name.startswith("x") and name != "fp"]
        return json.dumps(state(address=address) | {"listing": listing, "aliases": aliases})
    if command == "decode":
        token = request["word"].strip()
        if re.fullmatch(r"(?:0[bB])?[01]{32}", token):
            word = int(token, 2)
        elif re.fullmatch(r"0[xX][0-9a-fA-F]{1,8}|[0-9a-fA-F]{8}", token):
            word = int(token, 16)
        else:
            raise ValueError("Enter 32 binary digits, eight hex digits, or 0x followed by hex")
        return json.dumps(inspect_word(word))
    if sim is None:
        raise ValueError("Assemble a program first")
    event = None
    if command == "step":
        event = sim.step()
    elif command == "back":
        sim.back()
    elif command == "reset":
        sim.reset()
    elif command == "seed":
        if sim.total or sim.history:
            raise ValueError("Initialize memory before executing the first instruction")
        value = request["value"]
        if not -(1 << 31) <= value < 1 << 32:
            raise ValueError("Enter a 32-bit integer")
        sim.write_memory(address, value)
    elif command != "state":
        raise ValueError("Unknown simulator action")
    return json.dumps(state(event, address))
