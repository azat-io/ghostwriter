"""Plan a disposable trigger suite, run only with --model, or recount a saved run."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
variants = {
    "current": None,
    "intent": "Draft, edit, simplify, or review prose for a reader, including README introductions, PR descriptions, review comments, error messages, release notes, applications, and incident updates. Preserve facts and the author's voice.",
    "boundary": "Use when the requested output includes new or revised wording or editorial advice on technical or workplace text. Examples include README edits, PR descriptions, notices, and error messages. Skip code-only review, implementing exact strings, verbatim extraction, format conversion, installing a skill, and arithmetic alone.",
}


def load(path):
    return json.loads(path.read_text())


def recount(root):
    manifest = load(root / "manifest.json")
    assert manifest["suite"] == "triggers"
    cases = load(root / "cases.json")
    by_id = {str(item["id"]): item for item in cases}
    skipped = {(str(x["caseId"]), x["variant"], x["repeat"])
               for x in load(root / "skipped.json")} if (root / "skipped.json").exists() else set()
    counts = collections.defaultdict(collections.Counter)
    for t in manifest["trials"]:
        key, v, r = str(t["caseId"]), t["variant"], t["repeat"]
        item = by_id[key]
        group = ("named" if re.search(r"\bghostwriter\b", item["prompt"], re.I) else "unnamed")
        group += "-positive" if item["should_trigger"] else "-negative"
        row = counts[f"{v}/{group}"]
        row["planned"] += 1
        file = root / f"case-{key}" / v / f"run-{r}" / "result.json"
        if not file.exists():
            row["skipped" if (key, v, r) in skipped else "missing"] += 1
            continue
        record = load(file)
        assert (str(record["caseId"]), record["variant"], record["repeat"]) == (key, v, r)
        if record["status"] != "completed":
            row["infrastructure"] += 1
            continue
        if not record.get("trigger") or record["trigger"]["observed"] is None:
            row["undetermined"] += 1
            continue
        read = record["trigger"]["observed"]
        assert item["should_trigger"] == record["trigger"]["expected"]
        if item["should_trigger"]:
            row["hit" if read else "apparent_miss"] += 1
        else:
            row["apparent_false_activation" if read else "rejection"] += 1
    print(json.dumps(counts, sort_keys=True, indent=2))


def stage(args):
    root = Path.cwd()
    staging = root / ".eval-results"
    staging.mkdir(exist_ok=True)
    stage = Path(tempfile.mkdtemp(dir=staging, prefix="ux-"))
    suite = stage / "test/fixtures/triggers.json"
    suite.parent.mkdir(parents=True)
    shutil.copy("test/rubric.md", stage / "test")
    shutil.copytree("scripts", stage / "scripts")
    shutil.copy("package.json", stage)
    shutil.copy(here / "triggers.json", suite)
    shutil.copytree("skills/ghostwriter", stage / "skills/ghostwriter")
    file = stage / "skills/ghostwriter/SKILL.md"
    if args.variant != "current":
        text, replaced = re.subn(r"(?ms)^description:.*?(?=^license:)",
                                 "description: " + json.dumps(variants[args.variant]) + "\n",
                                 file.read_text(), count=1)
        assert replaced == 1
        file.write_text(text)
    # Only the staged SKILL.md differs. The native runner calls this copy current.
    command = ["node", "scripts/run-evaluations.js", "--suite", "triggers", "--all",
               "--variant", "current", "--runs", "3", "--jobs", "1", "--effort", "medium",
               "--retries", "0", "--output", "results"]
    plan = json.loads(subprocess.check_output([*command, "--dry-run"], cwd=stage))
    record = {"descriptionVariant": args.variant, "writerCalls": plan["plannedModelCalls"]["writer"],
              "sha256": {str(p.relative_to(stage)): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (file, suite, stage / "test/rubric.md")}}
    print(json.dumps(record, indent=2), flush=True)
    (stage / "selection.json").write_text(json.dumps(record, indent=2))
    if not args.model:
        shutil.rmtree(stage)
        return
    print("Run folder:", stage.relative_to(root), flush=True)
    raise SystemExit(subprocess.run([*command, "--model", args.model], cwd=stage).returncode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=variants, default="current")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--model", help="Make live calls using the named Codex model")
    group.add_argument("--recount", type=Path, help="Path to the directory containing manifest.json")
    args = parser.parse_args()
    if args.recount:
        recount(args.recount)
    else:
        stage(args)
