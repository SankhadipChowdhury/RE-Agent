from typing import TypedDict
class ReverseState(TypedDict):
    binary_path: str

    next_tool: str

    tool_outputs: dict

    facts: list[str]

    hypotheses: list[str]

    candidate_passwords: list[str]

    analysis_notes: list[str]
    
    gdb_state: dict

    ghidra_output: dict
    
    solved: bool
    
    flag: str

    flag_verified: bool  # True = binary confirmed correct, False = rejected or unknown

    false_flags: list[str]  # flags that were tested and rejected by the binary

    
    # current_task: str
    # discovered_functions: List[str]
    # strings_output: List[str]
    # file_output: str
    # checksec_output: str
    # disassembly_output: List[str]
