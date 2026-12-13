"""Build deterministic, hash-verified data packs. No build-time download or npm."""
from pathlib import Path
import argparse,hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parent.parent
LIBRARIES=('vanilla','else','cyclone')
COPYLEFT=re.compile(r'GNU\s+(?:Lesser\s+|Affero\s+)?General\s+Public\s+License|SPDX-License-Identifier:[^\n]*(?:AGPL|LGPL|GPL)-[0-9]',re.I)

def build(version):
    if not re.fullmatch(r'v[0-9]+[.][0-9]+[.][0-9]+',version):raise RuntimeError('Version must be vMAJOR.MINOR.PATCH')
    output=ROOT/'dist';output.mkdir(exist_ok=True)
    provenance=json.loads((ROOT/'provenance.json').read_text())
    catalog=json.loads((ROOT/'catalog.json').read_text())
    metadata=json.loads((ROOT/'metadata/help-metadata.json').read_text())
    by_id={e['id']:e for e in metadata['entries']}
    for example in catalog:
        example['name']=by_id[example['id']]['name']
        example['library']={'pd-help-':'vanilla','else-help-':'else','cyclone-help-':'cyclone'}[next(prefix for prefix in ('pd-help-','else-help-','cyclone-help-') if example['id'].startswith(prefix))]
    vanilla_search=json.loads((ROOT/'metadata/vanilla-search.json').read_text())
    index=dict(schema_version=1,version=version,repository='https://github.com/davehorner/pd-help',packs={})
    ids=set()
    for library in LIBRARIES:
        prefix={'vanilla':'pd-help-','else':'else-help-','cyclone':'cyclone-help-'}[library]
        examples=[e for e in catalog if e['id'].startswith(prefix)]
        for e in examples:
            if e['id'] in ids:raise RuntimeError('Duplicate help id')
            ids.add(e['id'])
        records={};files=[];search={}
        for entry in provenance['files']:
            if entry['library']!=library:continue
            relative=Path(entry['path'])
            if relative.is_absolute() or '..' in relative.parts or '\\' in entry['path']:raise RuntimeError('Unsafe asset path')
            data=(ROOT/'assets'/library/relative).read_bytes()
            if hashlib.sha256(data).hexdigest()!=entry['sha256']:raise RuntimeError('Upstream asset changed: '+str(relative))
            if entry['license'] not in ('MIT','BSD-3-Clause','WTFPL'):raise RuntimeError('Unapproved license: '+str(relative))
            if COPYLEFT.search(data.decode('utf-8',errors='replace')):raise RuntimeError('Copyleft declaration: '+str(relative))
            records['assets/'+relative.as_posix()]=data;files.append(dict(path=relative.as_posix(),sha256=entry['sha256'],bytes=len(data)))
        for example in examples:
            if example['path'] in vanilla_search:search[example['path']]=vanilla_search[example['path']]
            else:
                data=records['assets/'+example['path']].decode('utf-8',errors='replace')
                data=re.sub(r'(?m)^#A [0-9]+\s[\s\S]*?(?<!\\);\s*','',data)
                search[example['path']]=' '.join(sorted(set(data.lower().split())))
        selected={e['id'] for e in examples}
        evidence=dict(schema_version=1,entries=[e for e in metadata['entries'] if e['id'] in selected],search=search)
        records['metadata.json']=(json.dumps(evidence,ensure_ascii=True,separators=(',',':'))+'\n').encode()
        manifest=dict(schema_version=1,library=library,version=version,examples=examples,files=files,metadata='metadata.json')
        records['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
        for license in (ROOT/'licenses').iterdir():records['licenses/'+license.name]=license.read_bytes()
        destination=output/('help-'+library+'.zip')
        with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
            for name,data in sorted(records.items()):
                info=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        index['packs'][library]=dict(file=destination.name,sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),bytes=destination.stat().st_size,
            help_patches=len(examples),url=f'https://github.com/davehorner/pd-help/releases/download/{version}/{destination.name}',
            browser_url=f'https://davehorner.github.io/pd-help/{version}/{destination.name}')
        print(library,len(examples),'help patches;',destination.stat().st_size,'bytes')
    # Stable IDs are assigned in the source catalog and are never positional.
    # Keep them on rename/move; consumers use these IDs for links and saved state.
    index['entries']=[{key:e[key] for key in ('id','name','title','library','path')} for e in catalog]
    summary=[]
    for e in metadata['entries']:
        item={key:e.get(key) for key in ('source_sha256','id','name','filename','library','description','sound_behavior','sound_evidence','native_test','inventory','file_dependencies','interaction_tests','sound_tests','audition_tests')}
        if item['file_dependencies']:item['file_dependencies']={**item['file_dependencies'],'files':[]}
        item['native_test']={**item['native_test'],'diagnostics':[]}
        item['sound_tests']={platform:{'sound_behavior':record.get('sound_behavior','unknown')} for platform,record in (item['sound_tests'] or {}).items()}
        item['audition_tests']={platform:{key:record.get(key) for key in ('sound_behavior','status','console_message_count','console_error_count','elapsed_seconds','modified')} for platform,record in (item['audition_tests'] or {}).items()}
        summary.append(item)
    toc=dict(schema_version=1,version=version,examples=catalog,metadata=dict(schema_version=1,entries=summary,search={}))
    data=(json.dumps(toc,ensure_ascii=True,separators=(',',':'))+'\n').encode()
    (output/'catalog.json').write_bytes(data)
    index['catalog']=dict(file='catalog.json',bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),url=f'https://github.com/davehorner/pd-help/releases/download/{version}/catalog.json',browser_url=f'https://davehorner.github.io/pd-help/{version}/catalog.json')
    (output/'index.json').write_text(json.dumps(index,indent=2)+'\n')
    (output/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(output.iterdir()) if p.name!='SHA256SUMS'))
    return index
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--version',required=True);args=parser.parse_args();build(args.version)
