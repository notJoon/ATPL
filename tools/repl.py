# ATPL REPL. Each input reruns the whole session through atpl.Run, which is stateless.
# usage: python3 tools/repl.py      (Ctrl-D or :q quits, :reset forgets the session)
import readline  # noqa: F401  line editing and history for input()
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src" / "atpl.apln"
KINDS = {"syntax", "name", "length", "domain", "index"}

# Prints "ok", a show flag and the result rows, or "error", the kind and the line.
SCRIPT = """\
⎕FIX'file://{src}'
Out←{{⍞←⍵,⎕UCS 10}}
Kind←{{(2 6 5 11 3⍳⍵)⊃'syntax' 'name' 'length' 'domain' 'index',⊂⎕DMX.EM}}
Report←{{
    0::Out¨'error'(Kind ⎕DMX.EN)⎕DMX.Message
    c←atpl.Compile ⍵
    r←atpl.Execute c
    last←{{0=≢⍵:⍬ ⋄ ⊃⌽⍵}}¨c
    s←1⊃last
    assign←('V_'≡2↑s)∧'←'=⊃(+/∧\s∊'_',⎕A,⎕C ⎕A)↓s,' '
    show←(0<≢⊃c)∧({new}≤2⊃last)∧(3⊃last)∧~assign
    Out¨'ok'(⍕show),↓⍕r
}}
_←Report⊃⎕NGET'{code}'
⎕OFF 0
"""


def run(dyalog, lines, tmp):
    """Run session lines, return (ok, show, rows) or (error, kind, line)."""
    code = Path(tmp) / "code.atpl"
    script = Path(tmp) / "run.apls"
    code.write_text("\n".join(lines), encoding="utf-8")
    quote = lambda p: str(p).replace("'", "''")
    script.write_text(SCRIPT.format(src=quote(SRC), code=quote(code), new=len(lines)), encoding="utf-8")
    out = subprocess.run([dyalog, str(script)], capture_output=True, text=True).stderr.splitlines()
    if not out or out[0] not in ("ok", "error"):
        raise RuntimeError("\n".join(out) or "no output from Dyalog")
    return out[0], out[1], out[2:]


def main():
    dyalog = shutil.which("dyalogscript.bash")
    if not dyalog:
        sys.exit("dyalogscript.bash not found. Install Dyalog: mise run setup")
    print("toki! ATPL REPL. Ctrl-D or :q to quit, :reset to forget the session.")
    session = []
    with tempfile.TemporaryDirectory() as tmp:
        while True:
            try:
                line = input("> ")
            except EOFError:
                print()
                break
            if line.strip() == ":q":
                break
            if line.strip() == ":reset":
                session = []
                continue
            status, a, rest = run(dyalog, session + [line], tmp)
            if status == "error":
                print(f"pakala: {a} error" if a in KINDS else f"pakala: {a}")
                continue
            session.append(line)
            if a == "1":
                print("\n".join(rest))


if __name__ == "__main__":
    main()
