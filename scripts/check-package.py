#!/usr/bin/env python3
"""Check shipped skill entry points and local resource integrity without network access."""
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
metadata = json.loads((root / "marketplace.json").read_text())
entries = metadata["skills"]
assert {entry["name"] for entry in entries} == {"qumge", "qumge-publish"}
for entry in entries:
    skill = root / entry["path"]
    text = skill.read_text()
    assert text.startswith("---\n") and text.count("\n---") >= 1, skill
    frontmatter = text.split("---", 2)[1]
    name = re.search(r"^name: ([a-z0-9-]+)$", frontmatter, re.M)
    assert name and name[1] == entry["name"], skill
    assert re.search(r"^description: \S", frontmatter, re.M), skill
    for relative in re.findall(r"\]\(([^)]+)\)", text):
        if "://" not in relative and not relative.startswith("#"):
            target = (skill.parent / relative.split("#", 1)[0]).resolve()
            assert target.is_relative_to(skill.parent.resolve()), (skill, relative)
            assert target.is_file(), (skill, relative)
canonical = root / "skills/qumge-publish/references/qumge.example.json"
assert canonical.read_bytes() == (root / "references/qumge.example.json").read_bytes()
example = json.loads(canonical.read_text())
assert example["qumge"] == "2"
result = subprocess.run([sys.executable, str(root / "skills/qumge-publish/scripts/preflight.py"), str(canonical)], capture_output=True, text=True)
report = json.loads(result.stdout)
assert result.returncode == 1 and report["findings"], "Example URLs must not look deployed"
assert {finding["code"] for finding in report["findings"]} == {"https_url"}, report
for resource in ("scripts/preflight.py", "references/platform-access.md", "references/adaptation.md", "references/resume.md", "agents/openai.yaml"):
    assert (root / "skills/qumge-publish" / resource).is_file(), resource
# The consumer entry and fallback must each teach the complete metered order path.
for relative in ("SKILL.md", "references/api-reference.md"):
    text = (root / relative).read_text()
    for term in ("quote_cap", "quote_id", "idempotency_key", "capped_actual", "max_charge_micro_usd",
                 "amount_micro_usd", "expires_at", "quote_expired", "quote_contract_changed",
                 "quote_already_used", "get_cap_job", "metered-call.example.json"):
        assert term in text, (relative, "missing metered flow", term)
for relative in ("README.md", "README.zh-CN.md"):
    text = (root / relative).read_text()
    for term in ("quote_cap", "call_cap", "get_cap_job"):
        assert term in text, (relative, "missing metered flow", term)
flow = json.loads((root / "references/metered-call.example.json").read_text())
quote, call, poll = flow["steps"]
assert [step["tool"] for step in flow["steps"]] == ["quote_cap", "call_cap", "get_cap_job"]
for field in ("slug", "operation", "input"):
    assert quote["arguments"][field] == call["arguments"][field], field
assert call["arguments"]["quote_id"] == "<quote.quote_id>"
assert call["arguments"]["idempotency_key"], "Retries need one saved key"
assert poll["arguments"] == {"job_id": "<call.job_id>"}
assert flow["retry_call"] == call, "Uncertain responses must replay the same quote, input and key"
assert type(quote["arguments"]["max_charge_micro_usd"]) is int
assert flow["capped_actual_quote"]["tool"] == "quote_cap"
assert flow["capped_actual_quote"]["arguments"]["limits"]
assert all(type(value) is int and value > 0 for value in flow["capped_actual_quote"]["arguments"]["limits"].values())
print("OK: metered consumer guidance and quote/call/recovery example")
print("OK: consumer and publisher entries, self-contained resources and compatible managed-v2 examples")
