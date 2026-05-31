# Decompile.py

from ghidra.app.decompiler import DecompInterface

fm = currentProgram.getFunctionManager()

decomp = DecompInterface()

decomp.openProgram(currentProgram)

functions = fm.getFunctions(True)

for func in functions:

    result = decomp.decompileFunction(func, 60, monitor)

    # Skip external/thunk stubs that produce no C output
    if result is None or result.getDecompiledFunction() is None:
        print("\nFUNCTION:", func.getName(), "-> (no decompilation available)")
        continue

    print("\nFUNCTION:", func.getName())
    print(result.getDecompiledFunction().getC())