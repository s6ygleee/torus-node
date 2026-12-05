#!/usr/bin/env python3
"""Safely collect public Zenodo records for the Hilbert–Pólya follow-up.
Only records returned by the public API are marked verified; local candidates are retained on failure.
"""
from __future__ import annotations
import datetime as dt, json, urllib.parse, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/data/hilbert-polya-records.json'
QUERY='https://zenodo.org/api/records?'+urllib.parse.urlencode({'q':'Hilbert-Polya','sort':'-mostrecent','size':25})
def fetch():
    req=urllib.request.Request(QUERY,headers={'User-Agent':'torus-node-research-record/1.0'})
    with urllib.request.urlopen(req,timeout=25) as r: return json.load(r)
def main():
    old=json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {'records':[]}
    try:
        hits=fetch().get('hits',{}).get('hits',[])
        records=[]
        for item in hits:
            meta=item.get('metadata',{}); title=meta.get('title','')
            if 'hilbert' not in title.lower() or 'pol' not in title.lower(): continue
            doi=item.get('doi') or meta.get('doi'); url=item.get('links',{}).get('html') or (f'https://doi.org/{doi}' if doi else '')
            if not doi or not url: continue
            records.append({'id':str(item.get('id')),'title':title,'version':meta.get('version'),'authors':[c.get('name','') for c in meta.get('creators',[])],'publication_date':meta.get('publication_date'),'doi':doi,'url':url,'status':'Zenodo public metadata verified','source':'Zenodo API'})
        old['records']=records; old['last_checked']=dt.datetime.now(dt.timezone.utc).isoformat(); old['source_query']=QUERY; old['status']='ok'
    except Exception as exc:
        old['last_checked']=dt.datetime.now(dt.timezone.utc).isoformat(); old['status']='source_unavailable'; old['error']=str(exc)
    OUT.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(old['status'],len(old.get('records',[])))
if __name__=='__main__': main()
