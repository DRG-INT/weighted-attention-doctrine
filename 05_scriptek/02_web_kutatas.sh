#!/bin/zsh
# Elsődleges források letöltése LibreWolffal, lwdbg-n át (külön, eldobható profil).
W=${0:A:h:h}; export LWDBG_HOME=$W/02_kutatas/lwdbg; mkdir -p $LWDBG_HOME $W/02_kutatas/web; P=$(mktemp -d)
lwdbg launch --browser /Volumes/_ARCHIVE/Applications/LibreWolf.app --transport marionette --profile $P --json > $W/02_kutatas/lwdbg/launch.json 2>&1 &
L=$!
for i in {1..30}; do grep -q marionette_port $W/02_kutatas/lwdbg/launch.json && break; sleep 1; done; sleep 1
PORT=$(sed -n 's/.*"marionette_port": \([0-9]*\).*/\1/p' $W/02_kutatas/lwdbg/launch.json); echo port $PORT
: > $W/02_kutatas/web/index.tsv
while IFS='|' read -r n u; do
  [ -z "$n" ] && continue
  lwdbg eval --transport marionette --port $PORT --timeout 30 --json --url "$u" 'return JSON.stringify({t:document.title,u:location.href,x:(document.querySelector("main,article,#content,#bodyContent")||document.body).innerText.slice(0,60000)})' > $W/02_kutatas/web/$n.json 2> $W/02_kutatas/web/$n.err
  python3 -I - $W/02_kutatas/web/$n.json "$n" "$u" <<'P' >> $W/02_kutatas/web/index.tsv
import sys,json,hashlib,datetime
f,n,u=sys.argv[1:]
def find(x):
    if isinstance(x,str) and x.startswith('{"t"'): return json.loads(x)
    if isinstance(x,dict):
        for v in x.values():
            r=find(v)
            if r: return r
    if isinstance(x,list):
        for v in x:
            r=find(v)
            if r: return r
try: d=find(json.load(open(f)))
except Exception as e: d=None
if d:
    open(f[:-5]+'.txt','w').write(d['x']); print(n,u,d['t'][:90],len(d['x']),hashlib.sha256(d['x'].encode()).hexdigest()[:16],datetime.datetime.now(datetime.timezone.utc).isoformat()[:19]+'Z',sep='\t')
else: print(n,u,'HIBA',0,'','',sep='\t')
P
done < "${1:-$W/05_scriptek/forrasok_1.txt}"
kill $L 2>/dev/null; pkill -f -- "$P" 2>/dev/null; rm -rf $P
find $W/02_kutatas/web -name '*.err' -empty -delete; cat $W/02_kutatas/web/index.tsv
