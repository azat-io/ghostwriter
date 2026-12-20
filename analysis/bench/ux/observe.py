"""Offline control for trigger tracking. The substitute writer always opens the full skill."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def emit():
    args = sys.argv[1:]
    if args == ["--version"]:
        print("codex-cli trigger-control")
    elif "--help" in args:
        print("--json --ephemeral --ignore-user-config --skip-git-repo-check --sandbox "
              "--model --config --enable --disable --output-last-message --output-schema")
    elif args == ["features", "list"]:
        for flag in ["plugins", "apps", "memories", "multi_agent", "skip_host_skill_discovery"]:
            print(flag, "stable false")
    else:
        prompt = sys.stdin.read()
        assert "Available skill:" in prompt and "Name: ghostwriter" in prompt
        assert "Path: skill/ghostwriter/SKILL.md" in prompt and "should_trigger" not in prompt
        dest = Path(args[args.index("--output-last-message") + 1])
        dest.write_text("Synthetic output")
        repeat = int(dest.parent.name.split("-")[1])
        skill = "skill/ghostwriter/SKILL.md"
        command = ["cat", "cat -n", "awk 1"][repeat - 1] + " " + skill
        stdout = subprocess.check_output(command.split(), text=True)
        plain = stdout if repeat != 2 else "".join(x.split("\t", 1)[1]
                                                   for x in stdout.splitlines(keepends=True))
        assert plain == Path(skill).read_text()
        print(json.dumps({"type": "item.completed", "item": {
            "id": "t0", "type": "command_execution", "command": command,
            "exit_code": 0, "aggregated_output": stdout, "status": "completed"}}))
        print(json.dumps({"type": "turn.completed"}))


def simulate():
    here = Path(__file__).resolve().parent
    staging = Path(".eval-results").absolute()
    staging.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=staging) as scratch:
        root = Path(scratch)
        binary = root / "codex"
        binary.write_text("#!" + sys.executable + "\n" + Path(__file__).read_text())
        binary.chmod(0o700)
        for name in ("node", "cat", "awk"):
            (root / name).symlink_to(shutil.which(name))
        env = dict(PATH=str(root), HOME=str(root), CODEX_HOME=str(root / "home"),
                   LANG="C.UTF-8", TMPDIR=str(root))
        cmd = [sys.executable, str(here / "triggers.py")]
        result = subprocess.run([*cmd, "--model", "local-simulator"], text=True,
                                capture_output=True, env=env)
        assert result.returncode == 1 and result.stdout.count(" | completed | ") == 48, result.stderr
        stage = Path(result.stdout.split("Run folder: ")[1].splitlines()[0]).resolve()
        assert stage.parent == staging and stage.name.startswith("ux-")
        out = stage / "results"
        counts = json.loads(subprocess.check_output([*cmd, "--recount", out], env=env))
        summary = json.loads((out / "summary.json").read_text())["variants"]["current"]
        print(json.dumps({
            "type": "offline-control", "fullRead": 48, "callsToModels": 0,
            "actualMiss": 0, "actualFalseActivation": 24, "recorded": counts,
            "byRepeat": {i: {"method": method, "seen": [
                json.loads(f.read_text())["trigger"]["observed"]
                for f in sorted(out.glob(f"case-*/current/run-{i}/result.json"))]}
                for i, method in enumerate(("cat", "cat -n", "awk 1"), 1)},
            "runner": {k: summary[k] for k in ("passed", "failed", "graded", "passRate")},
        }, sort_keys=True, indent=2))
        shutil.rmtree(stage)


if __name__ == "__main__":
    if Path(sys.argv[0]).name == "codex":
        emit()
    else:
        simulate()
