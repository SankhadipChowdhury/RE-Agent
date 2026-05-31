from graph import graph

state={
    "binary_path": "Binaries/Reykjavik",
    # "binary_path": "Binaries/test",

    "next_tool": "",

    "tool_outputs": {},

    "facts": [],

    "hypotheses": [],

    "candidate_passwords": [],

    "analysis_notes": [],

    "gdb_state": {},

    "ghidra_output": {},

    "solved": False,

    "flag": "",

    "flag_verified": False,

    "false_flags": []
}

result=graph.invoke(state)

print("\n==============Result===============")
print(result.get("flag", "No flag found"))