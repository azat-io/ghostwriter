"""Local examples. Use a new, private Git repository inside a disposable checkout."""
from pathlib import Path
import os, tempfile, subprocess, json
results = {}
env = dict(os.environ, LC_ALL='C', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
           GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='fixture@example.invalid',
           GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='fixture@example.invalid',
           GIT_AUTHOR_DATE='2024-01-01T00:00:00Z', GIT_COMMITTER_DATE='2024-01-01T00:00:00Z')
with tempfile.TemporaryDirectory(dir='.') as name:
    root = Path(name).resolve()
    def git(*args):
        return subprocess.run(['git', *args], cwd=root, env=env, capture_output=True,
                              text=True, check=True).stdout.strip()
    def commit(path):
        (root/path).write_text(path+'\n')
        git('add', path)
        git('commit','-qm', path)
    git('init','-qb','main')
    results['version'] = git('--version')
    commit('base')
    git('switch','-qc','topic')
    commit('topic')
    before = git('rev-parse','HEAD')
    line = git('rebase','main')
    results['rebase-on-ancestor'] = {'message':line,'rewritten':before != git('rev-parse','HEAD')}
    git('switch','-q','main')
    commit('extra')
    git('switch','-q','topic')
    git('rebase','main')
    results['rebase-after-divergence'] = {'rewritten':before != git('rev-parse','HEAD')}
    git('switch','-q','main')
    commit('later')
    git('merge','--no-ff','-m','merge topic','topic')
    outputs = {args:'diff --git' in git('log', *args.split()) for args in
               ['-p -1', '-p -1 --diff-merges=first-parent', '-p -1 HEAD^']}
    results['merge-patch-visible'] = outputs
    (root/'local').write_text('untracked\n')
    (root/'topic').write_text('updated\n')
    git('stash')
    results['after-stash'] = git('status','--porcelain')
    git('stash','-u')
    results['after-stash-u'] = git('status','--porcelain')
    (root/'.gitignore').write_text('dist/\n')
    (root/'dist').mkdir()
    for item in ['tracked', 'fresh']:
        (root/'dist'/item).write_text('generated\n')
    git('add','-f', 'dist/tracked')
    git('commit', '-qm', 'tracked path')
    (root/'dist'/'tracked').write_text('new build\n')
    git('add', '.')
    results['ignored-paths-staged'] = git('diff', '--cached', '--name-only', '--', 'dist/').splitlines()
    assert results['ignored-paths-staged'] == ['dist/tracked']
    assert not results['rebase-on-ancestor']['rewritten']
    assert results['rebase-after-divergence']['rewritten']
    assert list(outputs.values()) == [False, True, True]
    assert results['after-stash']=='?? local' and not results['after-stash-u']
print(json.dumps(results, indent=2))
