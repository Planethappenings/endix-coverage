import subprocess, os, re
M='/home/claude/media/media/'; B='/home/claude/media/build/'
def run(a): 
    r=subprocess.run(['ffmpeg','-v','error','-y']+a,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-500:]); raise SystemExit(1)
ENC=['-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r','30']
def active(name,t,d):
    r=subprocess.run(['ffmpeg','-ss',str(t),'-t',str(d),'-i',M+f'trailers/{name}.mp4','-vf','cropdetect=30:2:1','-f','null','-'],capture_output=True,text=True)
    c=re.findall(r'crop=(\d+:\d+:\d+:\d+)',r.stderr)
    import collections
    w,h,x,y=map(int,collections.Counter(c).most_common(1)[0][0].split(':')) if c else (1600,900,0,0)
    if h>860: h,y=900,0
    if w>1560: w,x=1600,0
    return f'crop={w}:{h}:{x}:{y},'
def trailer(name,t,d,out,tall=False):
    a=active(name,t,d)
    vf=a+('scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900' if not tall else 'scale=-2:1280,crop=720:1280')
    run(['-ss',str(t),'-t',str(d),'-i',M+f'trailers/{name}.mp4','-vf',vf+',fps=30,setsar=1']+ENC+[out])
def creator(name,t,d,out):
    run(['-ss',str(t),'-t',str(d),'-i',M+f'creators/{name}.mp4','-vf','scale=720:1280,fps=30,setsar=1']+ENC+[out])
def tri(clips,d,out):
    a=[]
    for n,t in clips: a+=['-ss',str(t),'-t',str(d),'-i',M+f'creators/{n}.mp4']
    fc=(f"color=c=0x05080f:s=1600x900:r=30:d={d}[bg];"
        +''.join(f"[{i}:v]scale=-2:900,fps=30,setsar=1[v{i}];" for i in range(3))
        +"[bg][v0]overlay=17:0[a];[a][v1]overlay=547:0[b];[b][v2]overlay=1077:0,format=yuv420p")
    run(a+['-filter_complex',fc,'-t',str(d)]+ENC+[out])
WIDE=[('t','007',14.8,2.2),('t','dune',27.8,2.2),('3',[('explorer-stalker',0.5),('captain-007',18),('cloudual-everrail',42)],0,3.0),
 ('t','bf6',58.2,2.2),('t','crimson',24,2.2),('t','tombraider',62.8,2.0),('3',[('randy-arizona',20),('retro-grimkeep',1),('gem-wothunter2',17)],0,3.0),
 ('t','wwm',15.6,2.2),('t','tq2',45.5,2.2),('t','gothic',8.0,2.0),('3',[('captain-hol2',21),('explorer-tides',12),('cloudual-everrail',3)],0,3.0),
 ('t','roguetrader',41.6,2.0),('t','arkheron',6,2.0),('t','tides',14.6,2.2),('t','samurai',67,2.0)]
TALL=[('c','captain-007',18,2.2),('t','007',14.8,2.0),('c','explorer-stalker',0.5,2.4),('t','dune',27.8,2.0),('c','cloudual-everrail',42,2.2),('t','bf6',58.2,2.0),
 ('c','randy-arizona',20,2.2),('t','crimson',24,2.0),('c','retro-grimkeep',1,2.2),('t','tq2',45.5,2.0),('c','gem-wothunter2',17,2.2),('t','wwm',15.6,2.0),
 ('c','captain-hol2',21,2.2),('t','tombraider',62.8,2.0),('c','explorer-tides',12,2.2)]
for label,seq,tall in [('wide',WIDE,False),('tall',TALL,True)]:
    files=[]
    for i,(k,n,t,d) in enumerate(seq):
        out=B+f'{label}_{i:02d}.mp4'
        if k=='t': trailer(n,t,d,out,tall)
        elif k=='c': creator(n,t,d,out)
        else: tri(n,d,out)
        files.append(out)
    open(B+f'{label}.txt','w').write(''.join(f"file '{f}'\n" for f in files))
    run(['-f','concat','-safe','0','-i',B+f'{label}.txt','-c','copy',B+f'{label}_master.mp4'])
    print(label,'total',sum(s[3] for s in seq))
