"""Проверки распакованного analysis/. Запуск из корня checkout с pnpm install."""
import collections
import functools
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
BASE = 'bacf48d03172cccbb02e3705b5eea85137d987a6'
ID = re.compile(r'\b(?:BUG|RULE|ARCH|CTX|EVAL|TEST|UX|FEAT|DOCS|REL)-\d{3}\b')
SHA = re.compile('[0-9a-f]{40}')
LINE = re.compile(r'L(\d+)(?:-L?(\d+))?')
LABEL = re.compile(r'([.a-zA-Z0-9_/-]+):([0-9]+)(?:[-–—]([0-9]+))?')
HOST = 'github.com'
PROJECT = '/azat-io/ghostwriter/'
errors = []
counts = collections.Counter()


def fail(path, msg):
    errors.append(f'{path.relative_to(ROOT)} — {msg}')


def parse(texts):
    cmd = ['node', '--input-type=module', '-e', (TOOLS / 'markdown.mjs').read_text()]
    return json.loads(subprocess.check_output(cmd, input=json.dumps(texts), text=True))


@functools.cache
def source(sha, path):
    # Bound argument syntax even when the report comes from an untrusted ref.
    if not SHA.fullmatch(sha) or '..' in path.split('/') or ':' in path:
        return None
    obj = f'{sha}:{path}' if path else f'{sha}^{{tree}}'
    p = subprocess.run(['git', 'cat-file', '-t', obj], capture_output=True)
    if p.returncode:
        return None
    if p.stdout.strip() == b'tree':
        return 'tree', b''
    if not path or p.stdout.strip() != b'blob':
        return None
    return 'blob', subprocess.check_output(['git', 'show', '--no-ext-diff', '--no-textconv', obj])


@functools.cache
def git_anchors(sha, path):
    return parse([source(sha, path)[1].decode()])[0]['anchors']


def check_git(file, parts, label):
    kind, _, tail = parts.path[len(PROJECT):].partition('/')
    if kind not in ('blob', 'tree'):
        return
    sha, _, name = tail.partition('/')
    name = unquote(name.rstrip('/'))
    obj = source(sha, name)
    counts['git'] += 1
    if not obj or obj[0] != kind:
        fail(file, f'нет {kind} в Git или нужен полный SHA: {sha}/{name}')
        return
    fragment = unquote(parts.fragment)
    m = LINE.fullmatch(fragment)
    cite = LABEL.search(label.strip())
    if m:
        counts['lines'] += 1
        lo, hi = int(m[1]), int(m[2] or m[1])
        if not 1 <= lo <= hi <= len(obj[1].splitlines()):
            fail(file, f'нет строк {name}#{fragment} на {sha}')
    elif fragment and (not name.endswith('.md') or fragment not in git_anchors(sha, name)):
        fail(file, f'нет якоря {name}#{fragment} на {sha}')
    if cite and (not m or name != cite[1] or cite[2] != m[1] or (cite[3] and cite[3] != m[2])):
        fail(file, f'подпись {label} расходится с {name}#{fragment}')


def check_link(file, href, label):
    try:
        u = urlsplit(href)
        if u.username or u.password:
            raise ValueError('учётные данные в URL')
        if u.scheme:
            if u.scheme in ('http', 'https') and not u.hostname:
                raise ValueError('нет имени сервера')
            if u.scheme not in ('http', 'https', 'mailto'):
                raise ValueError('недопустимая схема')
            if u.hostname == HOST and u.path.startswith(PROJECT):
                return check_git(file, u, label)
            counts['external'] += 1
            return
        route = unquote(u.path, errors='strict')
        if u.netloc or route.startswith('/') or '\\' in route or not href:
            raise ValueError('нужна относительная ссылка')
        target = (file.parent / route).resolve() if route else file
        counts['local'] += 1
        if not target.is_relative_to(ROOT) or not target.exists():
            raise ValueError('нет цели внутри analysis')
        ids = ID.findall(label or '')
        if ids and target.parent == ROOT / 'prompts' and ids != [target.stem]:
            raise ValueError(f'подпись {label} не совпадает с ID файла')
        if u.fragment:
            frag = unquote(u.fragment, errors='strict')
            if target.is_dir():
                target /= 'README.md'
            counts['anchors'] += 1
            if frag not in docs.get(target, {}).get('anchors', []):
                raise ValueError('нет якоря')
    except (OSError, ValueError) as e:
        fail(file, str(e) if 'учётные' in str(e) else f'{e} — {href}')


def prompts():
    folder = ROOT / 'prompts'
    index = folder / 'README.md'
    summary = ROOT / 'README.md'
    for file in [summary, index, folder / '_TEMPLATE.md']:
        if file not in docs:
            fail(file, 'отсутствует')
    tasks = {}
    for path in folder.glob('*.md'):
        if path.name in ('README.md', '_TEMPLATE.md'):
            continue
        if not ID.fullmatch(path.stem):
            fail(path, 'неверный ID в имени')
            continue
        tasks[path.stem] = path
        titles = docs.get(path, {}).get('titles', [])
        if not titles or ID.findall(titles[0]) != [path.stem]:
            fail(path, 'первый H1 должен содержать только свой ID')
    counts['prompts'] = len(tasks)
    graph = {}
    for row in docs.get(index, {}).get('rows', []):
        if not row or not ID.search(row[0]):
            continue
        task = ID.search(row[0])[0]
        if task in graph or task not in tasks:
            fail(index, f'повтор или нет файла для {task}')
        if f']({task}.md)' not in row[0]:
            fail(index, f'нет прямой ссылки на файл в строке {task}')
        deps = ID.findall(row[-1])
        if len(set(deps)) != len(deps) or set(deps) - tasks.keys():
            fail(index, f'ошибка зависимостей {task} → {deps}')
        if re.search(r'[A-ZА-Я0-9]', ID.sub('', row[-1])) or (
                not deps and row[-1].strip() not in ('—', '-', 'нет')):
            fail(index, f'не распознаны зависимости {task} → {row[-1]}')
        if task in tasks:
            prompt = texts[tasks[task]]
            field = re.search(r'Зависимости — ([^.]+)\.', prompt)
            if not field or set(ID.findall(field.group(1))) != set(deps):
                fail(tasks[task], 'зависимости расходятся с индексом')
            target = re.search(r'git show "\$AUDIT:analysis/([^"]+)"', prompt)
            if not target or not (ROOT / target.group(1)).is_file():
                fail(tasks[task], 'нет материала для git show')
            if 'git fetch origin refs/heads/analysis/2026-12' not in prompt:
                fail(tasks[task], 'отсутствует проверенная ветка анализа')
        graph[task] = set(deps)
    if not tasks or tasks.keys() - graph.keys():
        fail(index, f'индекс пуст или не покрывает {sorted(tasks.keys() - graph.keys())}')
    seen = set()

    def visit(k, stack):
        if k in stack:
            fail(index, 'цикл ' + ' → '.join(stack + [k]))
        elif k not in seen:
            seen.add(k)
            for dep in graph.get(k, ()):
                visit(dep, stack + [k])

    for k in graph:
        visit(k, [])
    for path in [index, summary, *tasks.values()]:
        for ref in sorted(set(ID.findall(texts.get(path, ''))) - tasks.keys()):
            fail(path, f'неизвестный ID {ref}')
    linked = {Path(urlsplit(href).path).stem for href, _ in docs.get(summary, {}).get('links', [])
              if href.startswith(('prompts/', './prompts/'))}
    for ref in sorted(set(ID.findall(texts.get(summary, ''))) - linked):
        fail(summary, f'нет ссылки на промпт {ref}')
    for k in sorted(tasks.keys() - linked):
        print(f'Вне плана либо нет ссылки в сводке — {k}', file=sys.stderr)
    if not linked.intersection(tasks):
        fail(summary, 'нет ссылок на задачи плана')


def inspect(path):
    if path.is_symlink():
        fail(path, 'символическая ссылка')
        return
    if not path.is_file():
        return
    if path.suffix in ('.pyc', '.log', '.pem', '.key') or path.name in (
            '.env', 'trace.jsonl', 'auth.json', 'credentials.json'):
        fail(path, 'служебный файл в пакете')
        return
    try:
        txt = path.read_text(encoding='utf-8')
    except UnicodeError:
        fail(path, 'неизвестный бинарный файл')
        return
    counts['files'] += 1
    suspicious = re.compile(
        r'/(?:Users|home|workspace)/[a-z0-9._-]+|[A-Z]:\\Users\\|-----BEGIN [A-Z ]*PRIVATE KEY-----'
        r'|github_pat_[a-zA-Z0-9_]{30,}|gh[pousr]_[a-zA-Z0-9]{30,}|sk-[a-zA-Z0-9_-]{32,}'
        r'|AKIA[A-Z0-9]{16}|https?://[^/\s@]+:[^/\s@]+@|Bearer +[a-zA-Z0-9_.=-]{24,}', re.I)
    for i, line in enumerate(txt.splitlines(), 1):
        if suspicious.search(line):
            fail(path, f'строка {i} требует проверки на приватные данные')
    if path.suffix == '.md':
        texts[path] = txt
    if path.suffix == '.json':
        try:
            json.loads(txt)
        except ValueError as e:
            fail(path, str(e))
        for href in re.findall(r'https://github\.com/azat-io/ghostwriter/(?:blob|tree)/[^"\s)]+', txt):
            if href.endswith('/') and path.name == 'graph.json':
                continue  # URL prefix for constructing paths, not a standalone document.
            check_link(path, href, '')


def hashes():
    manifest = ROOT / 'bench/base-hashes.json'
    for name, expected in json.loads(manifest.read_text()).items():
        obj = source(BASE, name)
        if not obj or hashlib.sha256(obj[1]).hexdigest() != expected:
            fail(manifest, f'не совпадает BASE для {name}')
    seal = ROOT / 'bench/seal.sha256'
    entries = seal.read_text().splitlines()
    if sorted(e.split()[-1] for e in entries if e.strip()) != ['key.json', 'reserve.json']:
        fail(seal, 'печать должна содержать оба файла ровно по одному разу')
    for entry in entries:
        if len(entry.split()) != 2:
            fail(seal, 'неверный формат SHA-256')
            continue
        digest, name = entry.split()
        if name not in ('key.json', 'reserve.json'):
            fail(seal, 'неизвестный файл')
            continue
        file = seal.parent / 'reserve' / name
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            fail(seal, f'изменился резерв {name}')


if __name__ == '__main__':
    texts = {}
    for path in sorted(ROOT.rglob('*')):
        inspect(path)
    docs = dict(zip(texts, parse(list(texts.values())), strict=True))
    for path, doc in docs.items():
        for href, label in doc['links']:
            check_link(path, href, label)
    hashes()
    prompts()
    print(json.dumps(dict(counts, errors=len(errors)), sort_keys=True))
    for msg in sorted(set(errors)):
        print(msg, file=sys.stderr)
    sys.exit(1 if errors else 0)
