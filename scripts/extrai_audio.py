import json,sys,base64
src,dst=sys.argv[1],sys.argv[2]
arr=json.load(open(src))
for item in arr:
    t=item.get('text','')
    try: d=json.loads(t)
    except Exception: continue
    def find(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if k.lower() in('audio','audiobase64','audio_base64','base64') and isinstance(v,str) and len(v)>1000: return v
                r=find(v)
                if r: return r
        return None
    b=find(d)
    meta={k:v for k,v in d.items() if not (isinstance(v,str) and len(v)>1000)} if isinstance(d,dict) else {}
    print(json.dumps(meta)[:600])
    if b:
        open(dst,'wb').write(base64.b64decode(b)); print('ok',dst)
