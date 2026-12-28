"""Build test-cases/api-test-cases.md from the test docstrings + reports/junit.xml."""
import ast
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

results = {}
for tc in ET.parse(ROOT / "reports" / "junit.xml").getroot().iter("testcase"):
    status = "Pass"
    skipped = tc.find("skipped")
    if skipped is not None:
        bug = re.search(r"BUG-\d+", skipped.get("message", ""))
        status = f"Fail (known bug {bug.group(0)})" if bug else "Skipped"
    elif tc.find("failure") is not None or tc.find("error") is not None:
        status = "Fail"
    results[tc.get("name")] = status

rows = []
for path in sorted((ROOT / "api-tests").glob("test_*.py")):
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            doc = (ast.get_docstring(node) or "").strip()
            m = re.match(r"(TC-[A-Z]+-\d+):\s*(.*)", doc)
            if m:
                rows.append((m.group(1), m.group(2), path.name, results.get(node.name, "Not run")))
rows.sort()

passed = sum(r[3] == "Pass" for r in rows)
failed = sum(r[3].startswith("Fail") for r in rows)
lines = [
    "# API Test Cases & Results",
    "",
    "Executed automatically with pytest against `mobile-app-GoWaste@f3b726c` on 2026-12-28.",
    "Full HTML report: [`reports/api-test-report.html`](../reports/api-test-report.html).",
    "",
    f"**{passed} passed, {failed} failed** out of {len(rows)} cases. Bugs found in earlier runs are logged in [`bug-reports/`](../bug-reports/).",
    "",
    "| ID | Test case (expected behaviour) | File | Result |",
    "|---|---|---|---|",
] + [f"| {a} | {b} | `{c}` | {d} |" for a, b, c, d in rows]
(ROOT / "test-cases" / "api-test-cases.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{len(rows)} cases: {passed} pass, {failed} fail")
