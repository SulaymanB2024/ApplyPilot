"""DEV-3 keying bookkeeping: count and independence checks per keyer folder, then collect and build cases per ATS.

    check_and_collect.py status            every folder: rows written vs packet rows, independence scan
    check_and_collect.py collect <ats>     both keys complete -> k1/, k2/ (out_<n>.json) and adjudicated.py cases
Independence scan: every tool call in the folder's subagent transcript (agents.txt maps agent -> folder) that names a
path outside the folder, a relative or home path, the web, or another agent. Paths only, never file content.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

W = Path(__file__).resolve().parent
T = Path("/private/tmp/claude-501/-Users-sulaymanbowles-Projects-Portfolio-Site/8a8cac64-7d75-4868-ac23-14382385d2b3/tasks")
K = Path(__file__).resolve().parents[2]
PATH = re.compile(r"(/(?:Users|private|tmp|var|etc|opt|Library)[^\s'\"`;|&)]*)")
SAFE = ("/dev/null", "/usr/bin", "/bin", "/usr/local/bin", "/opt/homebrew/bin")


def agents() -> dict[str, str]:
    return {folder: agent for agent, folder in (line.split() for line in (W / "agents.txt").read_text().splitlines() if line.strip())}


def scan(agent: str, own: Path) -> tuple[int, list[str], str]:
    transcript, calls, flagged, model = T / f"{agent}.output", 0, [], ""
    if not transcript.exists():
        return 0, ["transcript missing"], ""
    for line in transcript.open(errors="replace"):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        message = event.get("message") or {}
        model = model or message.get("model", "")
        if message.get("role") != "assistant":
            continue
        for block in message.get("content") or []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            calls += 1
            text = json.dumps(block.get("input") or {}).replace("Application Support", "Application_Support")
            for path in PATH.findall(text):
                path = path.replace("Application_Support", "Application Support").rstrip(",.\\")
                if not path.startswith(str(own)) and not path.startswith(SAFE):
                    flagged.append(path)
            if re.search(r"\.\./|\bcd \.\.|~/|\$HOME|\bfind /|\bls /", text):
                flagged.append("relative or home path")
            if block.get("name") in {"WebFetch", "WebSearch", "Agent"}:
                flagged.append(block.get("name"))
    return calls, sorted(set(flagged)), model


def packet_rows(folder: Path, ats: str) -> int:
    return json.loads((folder / f"packet_{ats}.json").read_text())["rows_to_key_total"]


def status() -> None:
    mapping = agents()
    for part in ("greenhouse", "ashby", "lever", "greenhouse-r1", "lever-r1"):
        ats = part.removesuffix("-r1")
        for folder in sorted((W / part).glob("k[12]_p*")):
            rel = f"{part}/{folder.name}"
            out = folder / f"out_{ats}.json"
            rows = len(json.loads(out.read_text())["rows"]) if out.exists() else None
            calls, flagged, model = scan(mapping[rel], folder) if rel in mapping else (0, ["not launched"], "")
            print(f"{rel}: rows {rows}/{packet_rows(folder, ats)} model {model} calls {calls} flagged {flagged or 'none'}")


def collect(part: str) -> None:
    ats = part.removesuffix("-r1")
    capture = "captures-r1.json" if part.endswith("-r1") else "captures.json"
    folders = sorted((W / part).glob("k[12]_p*"))
    for key in ("k1", "k2"):
        dest = W / part / key
        dest.mkdir(exist_ok=True)
        for folder in [f for f in folders if f.name.startswith(key + "_")]:
            out = folder / f"out_{ats}.json"
            got = len(json.loads(out.read_text())["rows"]) if out.exists() else 0
            if got != packet_rows(folder, ats):
                sys.exit(f"{folder.name}: {got} rows, packet has {packet_rows(folder, ats)}")
            shutil.copy(out, dest / f"out_{folder.name.split('_p')[1]}.json")
    adj = W / part / "adj"
    adj.mkdir(exist_ok=True)
    for name in ("KEYING_RULES.md", "synthetic-applicant-v2.json"):
        shutil.copy(K / name, adj / name)
    for name in ("RULES_ADDENDUM_v4a.md", "RULES_ADDENDUM_v4c.md", "RULES_ADDENDUM_v4d.md", "RULES_ADDENDUM_v4e.md"):
        shutil.copy(K / "keyer" / name, adj / name)
    shutil.copy(K / "keyer/instructions/ADJUDICATE_v4e.md", adj / "ADJUDICATE.md")
    subprocess.run([sys.executable, "-I", str(K / "keyer/adjudicated.py"), "cases", str(K / f"dev3/{ats}/{capture}"),
                    str(W / part / "k1"), str(W / part / "k2"), str(adj)], check=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["status"]:
        status()
    elif sys.argv[1:2] == ["collect"] and len(sys.argv) == 3:
        collect(sys.argv[2])
    else:
        sys.exit(__doc__)
