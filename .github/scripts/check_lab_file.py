"""Checks cloud/lab.yml as the Cyber CTF launcher reads it (src-tauri/src/runtime/cloud_services/
lab_file.rs): only its keys, a cloud it knows, a positive hourly cost, each output and each
`{{ outputs.NAME }}` naming one the lab file maps to an output the module declares, and each var
or player_ip_var a variable the module declares."""
import re
import sys
from pathlib import Path

import yaml

MODULE = Path(sys.argv[1] if len(sys.argv) > 1 else "cloud")
KEYS = {"provider", "hourly_usd", "vars", "player_ip_var", "outputs", "checks", "message"}
problems = []
lab = yaml.safe_load((MODULE / "lab.yml").read_text())
tf = "\n".join(p.read_text() for p in MODULE.glob("*.tf"))
declared_outputs = set(re.findall(r'^output\s+"([^"]+)"', tf, re.M))
declared_vars = set(re.findall(r'^variable\s+"([^"]+)"', tf, re.M))

for key in set(lab) - KEYS:
    problems.append(f"unknown key `{key}`")
if lab.get("provider") not in {"aws", "azure", "gcp"}:
    problems.append("provider must be aws, azure or gcp")
hourly = lab.get("hourly_usd")
if hourly is not None and not (isinstance(hourly, (int, float)) and hourly >= 0):
    problems.append("hourly_usd must be a positive number")
outputs = lab.get("outputs") or {}
for name, output in outputs.items():
    if output not in declared_outputs:
        problems.append(f"outputs.{name}: the module declares no output `{output}`")
for name in list((lab.get("vars") or {})) + ([lab["player_ip_var"]] if lab.get("player_ip_var") else []):
    if name not in declared_vars:
        problems.append(f"`{name}`: the module declares no such variable")
for i, check in enumerate(lab.get("checks") or []):
    if set(check) != {"http"}:
        problems.append(f"checks[{i}]: a check is `http:` only")
texts = [c.get("http", "") for c in lab.get("checks") or []] + [lab.get("message") or ""]
for name in {n for t in texts for n in re.findall(r"\{\{\s*outputs\.(\w+)\s*\}\}", t)}:
    if name not in outputs:
        problems.append(f"`{{{{ outputs.{name} }}}}`: the lab file maps no output `{name}`")

for p in problems:
    print(f"{MODULE}/lab.yml: {p}", file=sys.stderr)
sys.exit(1 if problems else 0)
