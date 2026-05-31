import re
from tools import run_binary_with_flag

# Keywords that strongly indicate the binary accepted the input as correct
_SUCCESS_PATTERNS = re.compile(
    r'\b(correct|congrat|well\s*done|success|you\s*(got|win|did\s*it)|nicely\s*done|flag\s*accepted|access\s*granted|right)\b',
    re.IGNORECASE
)

# Keywords that indicate the binary rejected the input
_FAILURE_PATTERNS = re.compile(
    r'\b(wrong|incorrect|invalid|try\s*again|nope|no[,!.]|fail|bad|access\s*denied|rejected)\b',
    re.IGNORECASE
)


def _verdict(output: str) -> str:
    """Return 'true', 'false', or 'unknown' based on binary output keywords."""
    if _SUCCESS_PATTERNS.search(output):
        return "true"
    if _FAILURE_PATTERNS.search(output):
        return "false"
    return "unknown"


def flag_verifier_node(state):
    print("\n==============Flag Verifier Node===============")

    flag = state.get("flag", "")
    if not flag:
        print("No flag to verify — skipping.")
        return state

    binary = state["binary_path"]
    print(f"Testing flag: {flag}")

    result = run_binary_with_flag(binary, flag)

    stdin_out  = result["stdin_output"]
    argv_out   = result["argv_output"]

    print(f"[stdin] {stdin_out.strip()[:200]}")
    print(f"[argv]  {argv_out.strip()[:200]}")

    # Combine both outputs for a single verdict pass
    combined = stdin_out + "\n" + argv_out

    verdict = _verdict(combined)

    if verdict == "true":
        print(f"VERDICT: TRUE FLAG — binary accepted '{flag}'")
        state["flag_verified"] = True
        state["solved"] = True
        state["facts"].append(f"Flag VERIFIED by binary execution: {flag}")

    elif verdict == "false":
        print(f"VERDICT: FALSE FLAG — binary rejected '{flag}'")
        state["flag_verified"] = False
        state["solved"] = False          # reset so the loop continues searching
        # Store as false flag so the hunter won't re-report it
        if flag not in state["false_flags"]:
            state["false_flags"].append(flag)
        state["facts"].append(
            f"Flag '{flag}' was REJECTED by binary (false flag) — binary output: {combined.strip()[:300]}"
        )
        state["flag"] = ""

    else:
        # Binary gave no clear signal (no output, crash, etc.)
        # Keep solved=True so we don't loop forever; flag stays as best candidate
        print(f"VERDICT: UNKNOWN — binary gave no clear accept/reject signal")
        print(f"         Treating as candidate flag (manual verification recommended)")
        state["flag_verified"] = False
        state["facts"].append(
            f"Flag '{flag}' — binary gave no clear signal. Output: {combined.strip()[:300]}"
        )

    return state
