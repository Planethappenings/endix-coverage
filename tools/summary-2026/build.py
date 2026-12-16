import json, html, re
E='/home/claude/endix-coverage/summary-2026/'
src=open('/home/claude/endix-coverage/tools/summary-2026/data.js').read(); D=json.loads(src[src.index('{'):src.rindex('}')+1])
CONTACT='https://hellonord.se'
esc=html.escape
def fmt(n):
    if n>=1e6: return f"{n/1e6:.1f}M"
    if n>=1e3: return f"{round(n/1e3)}K"
    return str(n)
L=D['logos']
def logo(id,name,base=46,cls='logo'):
    if id not in L: return f'<span class="{cls} wordlogo" style="--h:{base*0.62:.0f}px">{esc(name)}</span>'
    w,h=L[id]; r=w/h
    hh=base*(r**-0.42) if r>1 else base*1.25
    hh=max(base*0.42,min(hh,base*1.35))
    return f'<img class="{cls}" src="img/logos/{id}.png" alt="{esc(name)}" width="{round(hh*r)}" height="{round(hh)}" style="height:{hh:.0f}px" loading="lazy">'
S=D['stats']; firsts=[g for s in D['studios'] for g in s['games'] if g['c']]
cover_list=[[g['c'],g['t']] for g in firsts]
# stats rows
def statrow(whole,dec,cap):
    return f'<div class="led rv"><span class="led-w">{whole}</span><span class="led-d">{dec}</span><span class="led-c">{cap}</span></div>'
vm=S['views']/1e6; w,d=f"{vm:.1f}".split('.')
stats=''.join([statrow(w,'.'+d,f"million views on {S['posts']} sponsored posts"),statrow(S['campaigns'],'','sponsored creator campaigns'),statrow(S['games'],'','games, from early demos to launch day'),
  statrow(S['studios'],'','studios and publishers'),statrow(S['partners'],'','agency partners who brought us in'),
  statrow(S['creators'],'','creators on the roster')])
# creator chips
CR={c['id']:c for c in D['creators']}
chips='<button class="chip is-on" data-cr="all" aria-pressed="true">All creators</button>'+''.join(
  f'<button class="chip" data-cr="{c["id"]}" aria-pressed="false"><img src="img/avatars/{c["id"]}.jpg" alt="" width="28" height="28">{esc(c["name"])}</button>' for c in D['creators'])
# studio rows
rows=''
for s in D['studios']:
    gs=''
    for g in s['games']:
        cr=' '.join(g['cr'])
        if g['c']:
            gs+=f'<figure class="game" data-cr="{cr}"><img src="img/covers/{g["c"]}.jpg" alt="{esc(g["t"])} box art" width="300" height="400" loading="lazy"><figcaption>{esc(g["t"])}</figcaption></figure>'
        else:
            gs+=f'<figure class="game" data-cr="{cr}"><div class="nocover"><span>{esc(g["t"])}</span></div><figcaption>{esc(g["t"])}</figcaption></figure>'
    n=len(s['games'])
    nm=f'<p class="studio-name">{esc(s["name"])}</p>' if s['id'] in ('owlcat','santa-barbara','bonfire') else f'<span class="vh">{esc(s["name"])}</span>'
    rows+=f'<div class="studio rv"><div class="studio-id">{logo(s["id"],s["name"],40)}{nm}</div><div class="studio-games">{gs}</div></div>'
# platforms
P=D['platforms']; mx=P[0]['views']; tot=sum(p['views'] for p in P)
bars=''.join(f'<div class="bar rv{" lead" if i==0 else ""}"><div class="bar-top"><span class="bar-name">{p["name"]}</span><span class="bar-val">{fmt(p["views"])}</span></div><div class="bar-track"><div class="bar-fill" style="--w:{p["views"]/mx*100:.1f}%"></div></div><p class="bar-note">{p["posts"]} posts, {fmt(p["avg"])} views per post, {p["views"]/tot*100:.0f}% of all views</p></div>' for i,p in enumerate(P))
share=round(P[0]['views']/tot*100)
# top
T=D['top']; t0=T[0]
def platline(pl): return ', '.join(f'{n} {fmt(v)}' for n,v in pl)
toprest=''.join(f'<li class="toprow rv"><img class="toprow-cover" src="img/covers/{t["cover"]}.jpg" alt="{esc(t["game"])} box art" width="72" height="96" loading="lazy"><div class="toprow-main"><p class="toprow-title"><img class="av" src="img/avatars/{t["cr"]}.jpg" alt="" width="28" height="28">{esc(t["creator"])}<span class="soft"> on </span>{esc(t["game"])}</p><p class="toprow-plat">{platline(t["plat"])}</p></div><div class="toprow-end"><span class="toprow-views">{fmt(t["views"])}</span><a class="watch" href="{esc(t["url"])}" target="_blank" rel="noopener">Watch</a></div></li>' for t in T[1:])
topfeature=f'''<figure class="feat rv"><div class="feat-img shutter"><img src="img/covers/{t0["cover"]}.jpg" alt="{esc(t0["game"])} box art" width="300" height="400"></div>
<figcaption><p class="feat-views">{fmt(t0["views"])}</p><p class="feat-title"><img class="av" src="img/avatars/{t0["cr"]}.jpg" alt="" width="36" height="36">{esc(t0["creator"])}<span class="soft"> on </span>{esc(t0["game"])}</p><p class="feat-plat">{platline(t0["plat"])}</p><a class="watch" href="{esc(t0["url"])}" target="_blank" rel="noopener">Watch the post</a></figcaption></figure>'''
# creators table
crrows=''.join(f'<tr class="rv"><td class="cr-who"><img src="img/avatars/{c["id"]}.jpg" alt="" width="44" height="44" loading="lazy"><a href="{esc(c["url"])}" target="_blank" rel="noopener">{esc(c["name"])}</a></td><td class="num">{c["campaigns"]}</td><td class="num">{c["games"]}</td><td class="cr-where">{esc(c["where"])}</td></tr>' for c in D['creators'])
# partners
parts=''.join(f'<li class="pl">{logo(p["id"],p["name"],52,"plogo")}<span class="vh">{esc(p["name"])}</span></li>' for p in D['partners'])
dl=D['direct']; direct=', '.join(dl[:-1])+' and '+dl[-1]
TPL=open('/home/claude/endix-coverage/tools/summary-2026/template.html').read()
out=TPL.replace('%%STATS%%',stats).replace('%%CHIPS%%',chips).replace('%%ROWS%%',rows).replace('%%BARS%%',bars).replace('%%SHARE%%',str(share)) \
 .replace('%%TOPFEAT%%',topfeature).replace('%%TOPREST%%',toprest).replace('%%CRROWS%%',crrows).replace('%%PARTNERS%%',parts).replace('%%DIRECT%%',direct) \
 .replace('%%COVERS%%',json.dumps(cover_list)).replace('%%CRDATA%%',json.dumps({c['id']:[c['name'],c['campaigns'],c['games']] for c in D['creators']})) \
 .replace('%%CONTACT%%',CONTACT).replace('%%NCAMP%%',str(S['campaigns'])).replace('%%NGAMES%%',str(S['games'])).replace('%%VIEWS%%',f"{vm:.1f}") \
 .replace('%%NPOSTS%%',str(S['posts'])).replace('%%NPART%%',str(S['partners'])).replace('%%NSTUD%%',str(S['studios'])).replace('%%FIRSTCOVER%%',firsts[0]['c']).replace('%%FIRSTTITLE%%',esc(firsts[0]['t']))
open(E+'index.html','w').write(out); print('built', len(out))
