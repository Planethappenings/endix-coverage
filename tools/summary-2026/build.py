import json, html
T='/home/claude/endix-coverage/tools/summary-2026/'; E='/home/claude/endix-coverage/summary-2026/'
src=open(T+'data.js').read(); D=json.loads(src[src.index('{'):src.rindex('}')+1])
CONTACT='https://hellonord.se'
esc=html.escape
def fmt(n):
    if n>=1e6: return f"{n/1e6:.1f}M"
    if n>=1e3: return f"{round(n/1e3)}K"
    return str(n)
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
    return ''.join(f'<div class="box"{" aria-hidden=\"true\"" if hidden else ""}><img src="img/covers/{g["c"]}.jpg" alt="{"" if hidden else esc(g["t"])}" width="300" height="400" loading="lazy"></div>' for g in lst)
ROWS=''.join(f'<div class="row" style="--dur:{durs[k]}">{boxes(r)}{boxes(r,True)}</div>' for k,r in enumerate(rows))
STUD=''.join(f'<div class="cell">{logo(s["id"],s["name"],50)}</div>' for s in sorted(D['studios'],key=lambda s:s['name'].lower()))
AG=''.join(f'<div class="cell">{logo(p["id"],p["name"],60)}</div>' for p in D['partners'])
P=D['platforms']; mx=P[0]['views']; tot=sum(p['views'] for p in P)
bars=''.join(f'<div class="bar rv{" top1" if i==0 else ""}"><div class="bar-top"><span class="bar-name">{p["name"]}</span><span class="bar-val">{fmt(p["views"])}</span></div><div class="bar-track"><div class="bar-fill" style="--w:{p["views"]/mx*100:.1f}%"></div></div><p class="bar-note">{p["posts"]} posts, {fmt(p["avg"])} views per post, {p["views"]/tot*100:.0f}% of all views</p></div>' for i,p in enumerate(P))
share=round(P[0]['views']/tot*100)
Tp=D['top']; t0=Tp[0]
def platline(pl): return ', '.join(f'{n} {fmt(v)}' for n,v in pl)
toprest=''.join(f'<li class="toprow rv"><img class="toprow-cover" src="img/covers/{t["cover"]}.jpg" alt="{esc(t["game"])} box art" width="72" height="96" loading="lazy"><div class="toprow-main"><p class="toprow-title"><img class="av" src="img/avatars/{t["cr"]}.jpg" alt="" width="28" height="28">{esc(t["creator"])}<span class="soft"> on </span>{esc(t["game"])}</p><p class="toprow-plat">{platline(t["plat"])}</p></div><div class="toprow-end"><span class="toprow-views">{fmt(t["views"])}</span><a class="watch" href="{esc(t["url"])}" target="_blank" rel="noopener">Watch</a></div></li>' for t in Tp[1:])
topfeature=f'''<figure class="feat rv"><div class="feat-img"><img src="img/covers/{t0["cover"]}.jpg" alt="{esc(t0["game"])} box art" width="300" height="400"></div>
<figcaption><p class="feat-views">{fmt(t0["views"])}</p><p class="feat-title"><img class="av" src="img/avatars/{t0["cr"]}.jpg" alt="" width="36" height="36">{esc(t0["creator"])}<span class="soft"> on </span>{esc(t0["game"])}</p><p class="feat-plat">{platline(t0["plat"])}</p><a class="watch" href="{esc(t0["url"])}" target="_blank" rel="noopener">Watch the post</a></figcaption></figure>'''
crrows=''.join(f'<tr class="rv"><td class="cr-who"><img src="img/avatars/{c["id"]}.jpg" alt="" width="44" height="44" loading="lazy"><a href="{esc(c["url"])}" target="_blank" rel="noopener">{esc(c["name"])}</a></td><td class="num">{c["campaigns"]}</td><td class="num">{c["games"]}</td><td class="cr-where">{esc(c["where"])}</td></tr>' for c in D['creators'])
vm=S['views']/1e6
out=open(T+'template.html').read()
for k,v in {'%%ROWS%%':ROWS,'%%STUDIOS%%':STUD,'%%AGENCIES%%':AG,'%%BARS%%':bars,'%%SHARE%%':str(share),'%%TOPFEAT%%':topfeature,'%%TOPREST%%':toprest,'%%CRROWS%%':crrows,
 '%%CONTACT%%':CONTACT,'%%NCAMP%%':str(S['campaigns']),'%%NGAMES%%':str(S['games']),'%%VIEWS%%':f"{vm:.1f}",'%%NPOSTS%%':str(S['posts']),'%%NPART%%':str(S['partners']),'%%NSTUD%%':str(S['studios'])}.items():
    out=out.replace(k,v)
assert '%%' not in out, out[out.index('%%')-40:out.index('%%')+40]
open(E+'index.html','w').write(out); print('built',len(out))
