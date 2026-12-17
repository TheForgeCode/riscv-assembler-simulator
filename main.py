"""RISC-V Assembly Toolchain and Interactive Simulator."""

import argparse
import sys

from Assembler import Assembler
from Simulator import Simulator, add_batch_arguments, add_options, batch_run
from debugger import Debugger
from isa import listing, load_words


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="Assemble a source file")
    assemble.add_argument("input")
    assemble.add_argument("output")
    add_batch_arguments(commands.add_parser("simulate", help="Execute and write a trace"))
    disassemble = commands.add_parser("disassemble", help="List decoded machine words")
    disassemble.add_argument("input")
    debug = commands.add_parser("debug", help="Start an interactive debugger")
    debug.add_argument("input")
    add_options(debug)
    args = parser.parse_args()
    try:
        if args.command == "assemble":
            Assembler().assemble(args.input, args.output)
        elif args.command == "simulate":
            return batch_run(args)
        elif args.command == "disassemble":
            for row in listing(load_words(args.input)):
                print(row)
        else:
            debugger = Debugger(Simulator(load_words(args.input),
<<<<<<< HEAD
                                          standard=args.standard, limit=args.limit, history=512))
=======
                                          standard=args.standard, limit=args.limit))
>>>>>>> 62cf3cb472cfa514882399da9dad97ddd55201ef
            while True:
                try:
                    debugger.cmdloop()
                    break
                except KeyboardInterrupt:
                    print("\nInterrupted. Simulator state is available.")
                    debugger.intro = None
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
