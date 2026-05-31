import subprocess
def run_command(cmd :list[str])->str:
    try:
        result=subprocess.run(
            cmd,capture_output=True,text=True
        )
        return result.stdout+result.stderr
    except Exception as e:
        return str(e)

def run_gdb(binary: str,commands: list[str])->str:
    print(f"Running GDB on {binary} with commands: {commands}")
    process=subprocess.Popen(
        ["gdb","-q",binary],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    script="\n".join(commands)
    script+="\nquit\n"

    out,err=process.communicate(script)
    return out+err

#string tool
def extract_strings(binary: str)->str:
    print(f"Extracting strings from {binary}...")
    return run_command(["strings",binary])
#checksec tool
def run_checksec(binary: str) -> str:
    return run_command(["checksec", binary])
#file tool
def file_info(binary: str) -> str:
    print(f"Running file command on {binary}...")
    return run_command(["file", binary])
#object tool
def disassemble(binary: str) -> str:
    return run_command(["objdump", "-d", binary])

#GDB Tools
#register tool
def get_registers(binary:str)->str:
    cmd=[
        "break main",
        "run",
        "info registers"
    ]
    return run_gdb(binary,cmd)
#Stack Dump tool
def dump_stack(binary:str)->str:
    cmd=[
        "break main",
        "run",
        "x/32x $rsp"
    ]
    return run_gdb(binary,cmd)
#Disassemble tool
def disassemble_function(binary:str,func:str)->str:
    cmd=[
        f"disassemble {func}"
    ]
    return run_gdb(binary,cmd)

#GHIDRA TOOL
def ghidra_analyze(binary: str) -> str:
    import os
    print(f"Running Ghidra analysis on {binary}...")

    # Resolve absolute path to the scripts directory
    scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ghidra-scripts")

    cmd = [
        "/opt/ghidra/support/analyzeHeadless",
        "/home/Sankhadip/ghidra_projects",
        "project1",
        "-import", binary,
        "-overwrite",                  # re-import if binary already exists in project
        "-scriptPath", scripts_dir,    # absolute path so Ghidra can locate the script
        "-postScript", "decompile.py", # just the filename, found via scriptPath
        "-noanalysis",                 # skip redundant pre-analysis pass (script does it)
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5-minute hard cap; Ghidra can be slow
        )
        raw = result.stdout + result.stderr

        # Strip noisy INFO/WARN lines so only decompilation output surfaces
        lines = raw.splitlines()
        filtered = [
            line for line in lines
            if not line.startswith("INFO") and not line.startswith("WARN")
        ]
        return "\n".join(filtered) if filtered else raw

    except subprocess.TimeoutExpired:
        return "ERROR: Ghidra analysis timed out after 300 seconds."
    except Exception as e:
        return f"ERROR: {str(e)}"

# FLAG VERIFIER TOOL
def run_binary_with_flag(binary: str, flag: str) -> dict:
    """
    Run the binary twice — once with the flag via stdin, once as argv[1].
    Returns a dict with keys:
        stdin_output  : combined stdout+stderr when flag is piped via stdin
        argv_output   : combined stdout+stderr when flag is passed as argument
    """
    print(f"Verifying flag '{flag}' against binary '{binary}'...")

    # --- stdin attempt ---
    try:
        r = subprocess.run(
            [binary],
            input=flag + "\n",
            capture_output=True,
            text=True,
            timeout=10
        )
        stdin_output = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        stdin_output = "TIMEOUT"
    except Exception as e:
        stdin_output = f"ERROR: {e}"

    # --- argv attempt ---
    try:
        r = subprocess.run(
            [binary, flag],
            capture_output=True,
            text=True,
            timeout=10
        )
        argv_output = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        argv_output = "TIMEOUT"
    except Exception as e:
        argv_output = f"ERROR: {e}"

    return {
        "stdin_output": stdin_output,
        "argv_output":  argv_output,
    }