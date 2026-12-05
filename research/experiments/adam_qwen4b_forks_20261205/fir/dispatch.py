"""Local tmux coordinator. GPU work runs on the allocated node via Fir login2."""
import datetime
import os
import shlex
import subprocess
import time
from pathlib import Path

ROOT="/scratch/memoozd/rrl/adam-qwen4b-fork-20261205"
FIR="8644661"
TRI="1489028"
AUDIT="1489294"
STATE=Path(os.environ["FIR_DISPATCH_STATE"])
TERMINAL={"FAILED","TIMEOUT","COMPLETED","OUT_OF_MEMORY","CANCELLED","NODE_FAIL","PREEMPTED","BOOT_FAIL","DEADLINE"}

def log(s):
    print(datetime.datetime.now().isoformat(timespec="seconds"),s,flush=True)

def remote(host,cmd):
    p=subprocess.run(["ssh","-o","BatchMode=yes","-o","ConnectTimeout=10",host,
        "bash -lc "+shlex.quote("set -eu; "+cmd)],text=True,capture_output=True,timeout=70)
    if p.returncode:
        raise RuntimeError(f"{host}: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout.strip()

def status(host,j):
    result=remote(host,f"sacct -X -nP -j {j} -o JobIDRaw,State")
    for line in result.splitlines():
        fields=line.split("|")
        if fields[0]==j: return fields[1].split()[0].rstrip("+")
    return "UNKNOWN"

def release_fallback():
    if (STATE/"owns-hold").exists() and status("trillium",TRI)=="PENDING":
        remote("trillium",f"scontrol release {TRI}")
        (STATE/"owns-hold").unlink()
        log("Released Trillium fallback")

def release_fir():
    # This is the user's dedicated sleeping reservation, never another job.
    remote("fir2",f"""j=$(squeue -h -j {FIR} -o '%j %u'); if test "$j" = 'h100_python_hold memoozd'; then scancel {FIR}; fi""")

previous=None

def poll():
    global previous
    fs,ts=status("fir2",FIR),status("trillium",TRI)
    phase=remote("fir2",f"cd {ROOT}; if test -e ops/phase; then cat ops/phase; fi")
    current=(fs,ts,phase)
    if current!=previous:
        log(f"Fir {fs}, Trillium {ts}, Fir phase {phase or chr(45)}")
        previous=current
    if phase=="complete":
        remote("fir2",f"cd {ROOT}; test -s summary.json; cd completion_audit; sha256sum -c outputs.sha256 >/dev/null")
        if (STATE/"owns-hold").exists() and ts=="PENDING":
            remote("trillium",f"""test "$(squeue -h -j {TRI} -o %r)" = JobHeldUser; scancel {AUDIT} {TRI}""")
        release_fir()
        log("Fir results verified; released reservation and retired duplicate fallback")
        return True
    if phase.startswith("failed:") or fs in TERMINAL:
        release_fallback()
        if phase.startswith("failed:") and fs=="RUNNING":
            release_fir()
        log(f"Fir stopped: {fs} {phase}; fallback status {ts}")
        return True
    if ts in {"RUNNING","COMPLETED","COMPLETING"}:
        # Require evidence of real training before giving up the spare reservation.
        working=remote("trillium",f"if test -s {ROOT}/train-0.jsonl; then echo yes; fi")
        if working=="yes" and not phase:
            release_fir()
            log("Trillium training confirmed; released redundant Fir hold")
            return True
        return False
    if fs!="RUNNING" or phase: return False
    if ts=="PENDING":
        reason=remote("trillium",f"squeue -h -j {TRI} -o %r")
        if reason=="JobHeldUser" and not (STATE/"owns-hold").exists():
            log("Pre-existing user hold; leave it intact")
        elif reason!="JobHeldUser":
            remote("trillium",f"scontrol hold {TRI}")
            (STATE/"owns-hold").touch()
        confirmed=remote("trillium",f"squeue -h -j {TRI} -o '%T %r'")
        if confirmed!="PENDING JobHeldUser":
            log("Could not confirm exclusive dispatch; retrying")
            return False
    elif ts not in TERMINAL:
        return False
    remote("fir2",f"bash -l {ROOT}/ops/enter_node.sh")
    log("Launched or confirmed compute-node tmux via fir2")
    return False

if __name__=="__main__":
    while True:
        try:
            if poll(): break
        except (RuntimeError,subprocess.TimeoutExpired,OSError) as exc:
            log(str(exc))
        time.sleep(45)
