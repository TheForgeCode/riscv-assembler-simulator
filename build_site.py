"""Stage GitHub Pages from the canonical sources."""
from pathlib import Path
from shutil import copy2, copytree

root = Path(__file__).resolve().parent
site = root / "build" / "site"
copytree(root / "web", site, dirs_exist_ok=True)
engine = site / "engine"
engine.mkdir(exist_ok=True)
for filename in ("Assembler.py", "Simulator.py", "isa.py", "browser_bridge.py"):
    copy2(root / filename, engine / filename)
examples = site / "examples"
examples.mkdir(exist_ok=True)
for program in (root / "examples").glob("*.asm"):
    copy2(program, examples / program.name)
