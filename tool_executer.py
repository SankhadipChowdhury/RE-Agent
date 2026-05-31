from tools import(
    extract_strings,
    get_registers,
    dump_stack,
    disassemble_function,
    run_checksec,
    file_info,
    ghidra_analyze
)

def tool_executor_node(state):

    binary = state["binary_path"]

    tool = state["next_tool"]

    print("\\n=========== TOOL EXECUTOR ===========")
    print("Running:", tool)

    output = ""

    # ========================================
    # STRINGS
    # ========================================

    if tool == "extract_strings":

        output = extract_strings(binary)

        # state["strings_output"] = output.splitlines()

    # ========================================
    # CHECKSEC
    # ========================================

    elif tool == "run_checksec":

        output = run_checksec(binary)
        # state["checksec_output"] = output

    # ========================================
    # FILE
    # ========================================

    elif tool == "file_info":

        output = file_info(binary)
        # state["file_output"] = output

    # ========================================
    # REGISTERS
    # ========================================

    elif tool == "get_registers":

        output = get_registers(binary)

        state["gdb_state"]["registers"] = output

    # ========================================
    # STACK
    # ========================================

    elif tool == "dump_stack":

        output = dump_stack(binary)

        state["gdb_state"]["stack"] = output

    # ========================================
    # DISASSEMBLE
    # ========================================

    elif tool == "disassemble_function":

        output = disassemble_function(
            binary,
            "main"
        )
        # state["disassembly_output"] = output.splitlines()
        

    # ========================================
    # GHIDRA
    # ========================================

    elif tool == "ghidra_analyze":

        output = ghidra_analyze(binary)

        state["ghidra_output"]["decompilation"] = output

    else:

        output = "Unknown tool"
    
    state["tool_outputs"][tool] = output

    state["analysis_notes"].append(
        f"Executed tool: {tool}"
    )

    # print(output[:4000])
    print(output)

    return state