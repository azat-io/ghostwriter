"""Recreate project installs and inspect Codex cards. No model request or global install."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

base = Path.cwd()
original = base / "skills/ghostwriter"
assert (original / "SKILL.md").is_file(), "Run from the Ghostwriter checkout"
report = {"profile": "isolated", "probes": {}}
probes = report["probes"]


def run(cwd, *cmd, allow=(0,)):
    p = subprocess.run(cmd, cwd=cwd, env=profile, text=True,
                       capture_output=True, timeout=150)
    if p.returncode not in allow:
        raise RuntimeError(f"{cmd[0]} {cmd[1]} exited {p.returncode}, check the installation")
    return p.returncode, re.sub(r"\x1b\[[?0-9;]*[a-zA-Z]", "", p.stdout + p.stderr)


def cli(project, *args, **kwargs):
    return run(project, "npx", "skills@1.11.0", *args, **kwargs)


def files(path):
    return {str(p.relative_to(path)): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def lock(project):
    return json.loads((project / "skills-lock.json").read_text())


def project(name):
    path = sandbox / name
    path.mkdir()
    run(path, "git", "init", "-q", "-b", "main")
    return path


def inspect(path):
    data = lock(path)
    return {
        "version": data["version"],
        "source": data["skills"]["ghostwriter"],
        "sameAsCheckout": files(path / skill) == files(original),
        "rules": len(files(path / skill / "rules")),
        "claudeLink": (path / ".claude/skills/ghostwriter").is_symlink(),
        "claudeSame": files(path / ".claude/skills/ghostwriter") == files(original),
    }


def cards(cwd, prompt, *options):
    # The debug dump stays in memory. Never save native prompts or session details.
    if not shutil.which("codex"):
        return None
    code, dump = run(cwd, "codex", "debug", "prompt-input", *options, prompt,
                     allow=(0, 1, 2))
    if code != 0:
        return {"debugExit": code}
    return {name: f"- {name}: " in dump for name in ["ghostwriter", "report-helper"]}


with tempfile.TemporaryDirectory(prefix=".ux-test-", dir=base) as directory:
    sandbox = Path(directory)
    profile = os.environ.copy()
    for key in ("HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME",
                "TMPDIR", "npm_config_cache", "CODEX_HOME", "CLAUDE_CONFIG_DIR"):
        profile[key] = str(sandbox / key)
        Path(profile[key]).mkdir()
    for key in ("GITHUB_TOKEN", "GH_TOKEN", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
        profile.pop(key, None)
    profile.update(DO_NOT_TRACK="1", DISABLE_TELEMETRY="1",
                   npm_config_yes="true", npm_config_audit="false", npm_config_fund="false")
    path = project("new")
    report["tools"] = {p: run(path, p, "--version")[1].strip().splitlines()[0]
                       for p in ("node", "npm", "git")}
    report["tools"]["skills"] = cli(path, "--version")[1].strip().splitlines()[0]
    report["tools"]["codex"] = run(path, "codex", "--version")[1].splitlines()[0] if shutil.which("codex") else None
    repo = "azat-io/ghostwriter"
    skill = Path(".agents/skills/ghostwriter")
    probes["listSource"] = "ghostwriter" in cli(path, "add", repo, "--list")[1]
    assert not (path / skill).exists()
    cli(path, "add", repo, "--skill", "ghostwriter", "--agent", "codex", "-y")
    probes["main"] = inspect(path)
    probes["rootList"] = "ghostwriter" in cli(path, "list")[1]
    probes["root"] = cards(path, "Edit this notice. Send your file today.")
    sub = path / "packages/worker/src"
    sub.mkdir(parents=True)
    (path / "package.json").write_text('{"private":true,"workspaces":["packages/*"]}')
    (sub.parent / "package.json").write_text('{"name":"worker","private":true}')
    probes["sub"] = cards(sub, "Use $ghostwriter to edit this notice. Select Retry.")
    probes["subList"] = "ghostwriter" in cli(sub, "list")[1]
    probes["subCheckGlobal"] = "No global skills tracked" in cli(sub, "check")[1]
    code, msg = cli(path, "check")
    probes["check"] = {"exit": code, "current": "up to date" in msg}
    code, msg = cli(path, "update", "ghostwriter", "-p", "-y")
    probes["update"] = {"exit": code, "current": "up to date" in msg,
                        "unchanged": inspect(path) == probes["main"]}
    other = path / ".agents/skills/report-helper/SKILL.md"
    other.parent.mkdir()
    other.write_text("---\nname: report-helper\ndescription: Draft and revise progress reports and incident reports for a technical audience.\n---\n# Report helper\n\nKeep facts intact and separate assumptions.\n")
    probes["both"] = cards(path, "Edit this incident report. Imports failed during the rollout.")
    goal = path / skill / "rules/goal.md"
    backed_up = goal.read_bytes()
    goal.write_bytes(backed_up + b"\nSynthetic local note.\n")
    code, msg = cli(path, "check", allow=(0, 1))
    probes["drift"] = {"exit": code, "local": "has local changes" in msg, "current": "up to date" in msg}
    code, msg = cli(sub, "check", allow=(0, 1))
    probes["subDrift"] = {"exit": code, "local": "has local changes" in msg,
                          "global": "No global skills tracked" in msg}
    goal.write_bytes(backed_up)
    restore = project("restore")
    shutil.copy(path / "skills-lock.json", restore)
    cli(path, "remove", "ghostwriter", "-y")
    probes["remove"] = {"missing": not (path / skill).exists(),
                        "lockEmpty": not lock(path)["skills"], "otherKept": other.is_file()}
    probes["afterRemove"] = cards(path, "Edit this incident report. Imports failed during the rollout.")
    opts = ["--enable", "skip_host_skill_discovery", "-c", "project_doc_max_bytes=0",
            "-c", 'web_search="disabled"', "--disable", "plugins", "--disable", "apps",
            "--disable", "memories", "--disable", "multi_agent"]
    for label in ("ghostwriter-eval-sample", "ghostwriter-grade-sample"):
        nested = path / "tmp" / label
        nested.mkdir(parents=True)
        probes[label] = cards(nested, "Edit this report", *opts)
    probes["explicitlyDisabled"] = cards(nested, "Edit this report", *opts, "-c",
                                         'skills.config=[{path=' + json.dumps(str(other)) + ',enabled=false}]')
    sibling = project("sibling")
    probes["sibling"] = cards(sibling, "Edit this report", *opts)
    cli(restore, "install", "--frozen-lockfile", "--agent", "codex", "claude-code")
    probes["restored"] = inspect(restore)
    tag = project("tag")
    cli(tag, "add", "https://github.com/azat-io/ghostwriter/tree/v0.1.0/skills/ghostwriter",
        "--skill", "ghostwriter", "--agent", "codex", "claude-code", "-y")
    probes["tag"] = inspect(tag)
    print(json.dumps(report, indent=2, sort_keys=True))
