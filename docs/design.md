# Design and architecture

The assembler and simulator use a common zero-based byte address space for code. A text machine word maps to its index times four. Code is immutable within a session. Data memory is a separate sparse dictionary that stores aligned 32-bit words. Register values are stored as unsigned bit patterns. Signed operations interpret those bits as two's complement when needed.

The assembler uses one encoder per instruction format. Its first pass strips comments, validates and records labels, and collects source lines with instruction addresses. The second pass encodes those same instructions, computing a label's displacement relative to the instruction's PC. The saved line numbers let encoding errors point back to the original source. Complete encoding precedes opening the output file.

The assembler's instruction table supplies opcode and function matches for the shared decoder. The decoder reconstructs immediate fields and rejects unsupported combinations. The disassembler formats the decoded instruction with numeric operands. The simulator uses the same decoded fields to evaluate an instruction.

A simulator session owns code, registers, memory, PC, counters and status. Each successful step computes the result and validates alignment before committing register and memory changes. A transfer to an aligned address outside the program executes and then reports an unavailable next fetch. Batch simulation writes each completed step to the trace as it runs. Halt markers produce a trace row without incrementing the instruction counters.

The debugger holds a reference to that session plus a set of breakpoints and the address of the last breakpoint pause. The pause address gives the next continue command a one-instruction bypass. Inspection reads simulator state directly. Reset restores the session's initial state, then clears the last pause so breakpoints can trigger again immediately.
