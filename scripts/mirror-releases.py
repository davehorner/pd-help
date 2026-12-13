"""Mirror published packs for browser CORS; retain every published version."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,shutil
ROOT=Path(__file__).resolve().parent.parent
site=ROOT/'.site';site.mkdir(exist_ok=True)
releases=json.loads(subprocess.check_output(['gh','release','list','--repo','davehorner/pd-help','--limit','100','--json','tagName,isDraft'],text=True))
for release in releases:
    if release['isDraft']:continue
    tag=release['tagName']
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d)
        subprocess.run(['gh','release','download',tag,'--repo','davehorner/pd-help','--pattern','*.json','--pattern','*.zip','--dir',str(temp)],check=True)
        index=json.loads((temp/'index.json').read_text());assert index['version']==tag
        for record in [*index['packs'].values(),*([index['catalog']] if 'catalog' in index else [])]:
            path=temp/record['file'];assert path.parent==temp and hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
        target=site/tag;shutil.copytree(temp,target,dirs_exist_ok=True)
(site/'index.html').write_text('<!doctype html><title>pd-help</title><h1>pd-help release packs</h1>'+''.join('<p>'+r['tagName']+'</p>' for r in releases if not r['isDraft']))
(site/'.nojekyll').touch()
