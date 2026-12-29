import json, html
T='/home/claude/endix-coverage/tools/summary-2026/'; E='/home/claude/endix-coverage/summary-2026/'
src=open(T+'data.js').read(); D=json.loads(src[src.index('{'):src.rindex('}')+1])
CONTACT='https://hellonord.se'
esc=html.escape
def fmt(n):
    if n>=1e6: return f"{n/1e6:.1f}M"
    if n>=1e3: return f"{round(n/1e3)}K"
    return str(n)
import os
CU=D.get('coverurl',{})
def cov(c): return f'img/covers/{c}.jpg' if os.path.exists(E+f'img/covers/{c}.jpg') else CU[c]
L=D['logos']
def logo(id,name,base):
    if id not in L: return f'<span class="wordlogo">{esc(name)}</span>'
    w,h=L[id]; r=w/h
    hh=base*(r**-0.45) if r>1 else base*1.2
    hh=max(base*0.38,min(hh,base*1.3)); ww=hh*r
    if ww>base*4.4: ww=base*4.4; hh=ww/r
    return f'<img src="img/logos/{id}.png" alt="{esc(name)}" width="{round(ww)}" height="{round(hh)}" style="height:{hh:.0f}px" loading="lazy">'
S=D['stats']
games=[g for s in D['studios'] for g in s['games'] if g['c']]
# spread studios across rows so neighbours vary: deal round robin
rows=[[],[],[]]
for i,g in enumerate(games): rows[i%3].append(g)
durs=['74s','92s','66s']
def boxes(lst,hidden=False):
    return ''.join(f'<div class="box"{" aria-hidden=\"true\"" if hidden else ""}><img src="{cov(g["c"])}" alt="{"" if hidden else esc(g["t"])}" width="300" height="400" loading="lazy"></div>' for g in lst)
trows=[[],[],[],[],[]]
for i,g in enumerate(games[::-1]): trows[i%5].append(g)
tdurs=['90s','70s','110s','80s','100s']
TALKROWS=''.join(f'<div class="talk-row" style="--dur:{tdurs[k]}">'+''.join(f'<img src="{cov(g["c"])}" alt="" width="300" height="400" loading="lazy">' for g in r+r)+'</div>' for k,r in enumerate(trows))
ROWS=''.join(f'<div class="row" style="--dur:{durs[k]}">{boxes(r)}{boxes(r,True)}</div>' for k,r in enumerate(rows))
STUD=''.join(f'<div class="cell">{logo(s["id"],s["name"],50)}</div>' for s in sorted(D['studios'],key=lambda s:s['name'].lower()))
AG=''.join(f'<div class="cell">{logo(p["id"],p["name"],60)}</div>' for p in D['partners'])
P=D['platforms']; mx=P[0]['views']; tot=sum(p['views'] for p in P)
bars=''.join(f'<div class="bar rv{" top1" if i==0 else ""}"><div class="bar-top"><span class="bar-name">{p["name"]}</span><span class="bar-val">{fmt(p["views"])}</span></div><div class="bar-track"><div class="bar-fill" style="--w:{p["views"]/mx*100:.1f}%"></div></div><p class="bar-note">{p["posts"]} posts, {fmt(p["avg"])} views per post, {p["views"]/tot*100:.0f}% of all views</p></div>' for i,p in enumerate(P))
share=round(P[0]['views']/tot*100)
Tp=D['top']; t0=Tp[0]
def platline(pl): return ', '.join(f'{n} {fmt(v)}' for n,v in pl)
toprest=''.join(f'<li class="toprow rv"><img class="toprow-cover" src="{cov(t["cover"])}" alt="{esc(t["game"])} box art" width="72" height="96" loading="lazy"><div class="toprow-main"><p class="toprow-title"><img class="av" src="img/avatars/{t["cr"]}.jpg" alt="" width="28" height="28">{esc(t["creator"])}<span class="soft"> on </span>{esc(t["game"])}</p><p class="toprow-plat">{platline(t["plat"])}</p></div><div class="toprow-end"><span class="toprow-views">{fmt(t["views"])}</span><a class="watch" href="{esc(t["url"])}" target="_blank" rel="noopener">Watch</a></div></li>' for t in Tp[1:])
topfeature=f'''<figure class="feat rv"><div class="feat-img"><img src="{cov(t0["cover"])}" alt="{esc(t0["game"])} box art" width="300" height="400"></div>
<figcaption><p class="feat-views">{fmt(t0["views"])}</p><p class="feat-title"><img class="av" src="img/avatars/{t0["cr"]}.jpg" alt="" width="36" height="36">{esc(t0["creator"])}<span class="soft"> on </span>{esc(t0["game"])}</p><p class="feat-plat">{platline(t0["plat"])}</p><a class="watch" href="{esc(t0["url"])}" target="_blank" rel="noopener">Watch the post</a></figcaption></figure>'''
crrows=''.join(f'<tr class="rv"><td class="cr-who"><img src="img/avatars/{c["id"]}.jpg" alt="" width="44" height="44" loading="lazy"><a href="{esc(c["url"])}" target="_blank" rel="noopener">{esc(c["name"])}</a></td><td class="num">{c["campaigns"]}</td><td class="num">{c["games"]}</td><td class="cr-where">{esc(c["where"])}</td></tr>' for c in D['creators'])

CLIP={('captain','007 First Light'):'captain-007',('explorer','S.T.A.L.K.E.R. 2: Cost of Hope'):'explorer-stalker',('captain','High on Life 2'):'captain-hol2',
 ('cloudual','GrimKeep'):'cloudual-grimkeep',('retro','GrimKeep'):'retro-grimkeep',('cloudual','EverRail'):'cloudual-everrail',('gem','Way of the Hunter 2'):'gem-wothunter2',('explorer','Tides of Tomorrow'):'explorer-tides'}
import os
seen=set(); picks=[]
for t in D['top']:
    k=(t['cr'],t['game'])
    if t['cr'] in ('randy','04am') or k in seen or k not in CLIP or not os.path.exists(E+f'video/top/{CLIP[k]}.mp4'): continue
    seen.add(k); picks.append((t,CLIP[k]))
def clipcard(t,c,hidden=False):
    ah=' aria-hidden="true" tabindex="-1"' if hidden else ''
    return (f'<a class="clip" href="{esc(t["url"])}" target="_blank" rel="noopener"{ah}><img src="img/top/{c}.jpg" alt="" width="480" height="854" loading="lazy">'
            f'<video muted loop playsinline preload="none" data-src="video/top/{c}.mp4" poster="img/top/{c}.jpg" aria-label="{esc(t["creator"])} on {esc(t["game"])}"></video>'
            f'<span class="clip-info"><span class="clip-views">{fmt(t["views"])}</span><span class="clip-who"><img src="img/avatars/{t["cr"]}.jpg" alt="" width="24" height="24">{esc(t["creator"])}</span><span class="clip-game">{esc(t["game"])}</span></span></a>')
CLIPS=''.join(clipcard(t,c) for t,c in picks)+''.join(clipcard(t,c,True) for t,c in picks)
TEAM=''.join(f'<article class="member rv"><div class="member-pic"><img src="img/team/{m["id"]}.jpg" alt="{esc(m["name"])}" width="600" height="600" loading="lazy"></div><h3>{esc(m["name"])}</h3><p class="member-reach">{m["reach"].split(" ")[0]}<span>{m["reach"].split(" ",1)[1]}</span></p><p class="member-meta">{esc(m["meta"])}</p><p class="member-where">{esc(m["where"])}</p><a class="btn magnetic" href="{esc(m["kit"])}" target="_blank" rel="noopener"><span>Media kit</span></a></article>' for m in D['team'])
print('clips',[c for t,c in picks])
HXLOGOS=''.join(f'<img src="img/logos/{x["id"]}.png" alt="">' for x in D['studios']+D['partners'] if x['id'] in L)
print('hx logos',HXLOGOS.count('<img'))
vm=S['views']/1e6
out=open(T+'template.html').read()
for k,v in {'%%ROWS%%':ROWS,'%%STUDIOS%%':STUD,'%%AGENCIES%%':AG,'%%BARS%%':bars,'%%SHARE%%':str(share),'%%CLIPS%%':CLIPS,'%%HXLOGOS%%':HXLOGOS,'%%TEAM%%':TEAM,
 '%%CONTACT%%':CONTACT,'%%NCAMP%%':str(S['campaigns']),'%%NGAMES%%':str(S['games']),'%%VIEWS%%':f"{vm:.1f}",'%%NPOSTS%%':str(S['posts']),'%%NPART%%':str(S['partners']),'%%NSTUD%%':str(S['studios'])}.items():
    out=out.replace(k,v)
assert '%%' not in out, out[out.index('%%')-40:out.index('%%')+40]
open(E+'index.html','w').write(out); print('built',len(out))
