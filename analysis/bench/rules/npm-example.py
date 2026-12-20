"""Counterexample and positive controls in disposable local folders, no dependencies."""
import tempfile, os, json, subprocess
from pathlib import Path

results={}
with tempfile.TemporaryDirectory(dir='.') as directory:
    root=Path(directory).resolve()
    env=dict(os.environ,HOME=str(root),npm_config_cache=str(root/'cache'),
             npm_config_userconfig=os.devnull,npm_config_offline='true')
    results['version']=subprocess.check_output(['npm','--version'],cwd=root,env=env,text=True).strip()
    project={'name':'probe','version':'1.0.0'}
    lock={**project,'lockfileVersion':3,'requires':True,'packages':{'':project}}
    for filename in ['none','package-lock.json','npm-shrinkwrap.json']:
        folder=root/filename
        folder.mkdir()
        (folder/'package.json').write_text(json.dumps(project))
        if filename!='none': (folder/filename).write_text(json.dumps(lock))
        run=subprocess.run(['npm','ci','--ignore-scripts','--no-fund','--no-audit','--offline'],
                         cwd=folder,env=env,capture_output=True,text=True)
        results[filename]=run.returncode
    assert results['none'] and results['package-lock.json']==results['npm-shrinkwrap.json']==0
print(json.dumps(results,indent=2))
