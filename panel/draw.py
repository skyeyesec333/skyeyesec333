"""Draws the contribution panel from GitHub's public calendar. Usage: draw.py <calendar.html> <output folder>"""
import base64,datetime as dt,random,re,sys
from pathlib import Path
HERE,OUT=Path(__file__).parent,Path(sys.argv[2])
s=open(sys.argv[1]).read();random.seed(7)
tip={k:v for k,v in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)<',s)}
D={}
for td in re.findall(r'<td[^>]*data-date=[^>]*>',s):
    a=dict(re.findall(r'([\w-]+)="([^"]*)"',td));m=re.match(r'([\d,]+) contribution',tip.get(a['id'],''));D[dt.date.fromisoformat(a['data-date'])]=(int(m[1].replace(',','')) if m else 0,int(a['data-level']))
days=sorted(D);tot=int(re.search(r'([\d,]+)\s+contributions?\s+in the last year',s)[1].replace(',',''))
assert abs(sum(D[d][0] for d in days)-tot)<=max(5,tot*.01)
active=sum(D[d][0]>0 for d in days);best=max(days,key=lambda d:D[d][0])
start=days[0]-dt.timedelta((days[0].weekday()+1)%7);wk=lambda d:(d-start).days//7
N=wk(days[-1])+1;W=[0]*N
for d in days:W[wk(d)]+=D[d][0]
# blue is a day, teal is the weekly curve, amber is the best day
PANEL,GRID,WHITE,TEXT,MUTED,BLUE,TEAL,AMBER='#0a0a0a','#191919','#ffffff','#ededed','#a1a1a1','#52a8ff','#0ac7b4','#ffb224'
RAMP=['#1a1a1a','#12395f','#1f6bb5','#52a8ff','#c4e1ff'];LIT=['#26333f','#2f86d8','#8ccaff','#e2f1ff','#ffffff']
GL=[[7,5,5,5,7],[2,6,2,2,7],[7,1,7,4,7],[7,1,7,1,7],[5,5,7,1,1],[7,4,7,1,7],[7,4,7,5,7],[7,1,1,2,2],[7,5,7,5,7],[7,5,7,1,7]]
BAYER=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5]
font=''.join(f'@font-face{{font-family:G;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode((HERE/f"mono-{w}.woff2").read_bytes()).decode()})}}' for w in(400,600))
LOOP=9   # one pass of the light, seconds
def draw(w,pad,weeks,phone):
    P=(w-2*pad+3)/weeks;cell=P-3;f0=N-weeks;o=[];fmt=lambda d:f'{d:%b} {d.day}'
    T=lambda x,y,t,c=MUTED,z=15,b=0,end=0:o.append(f'<text x="{x:.1f}" y="{y:.0f}" fill="{c}" font-size="{z}"{" font-weight=\"600\"" if b else ""}{" text-anchor=\"end\"" if end else ""}>{t}</text>')
    at=lambda x:f'--d:{(x-pad)/(w-2*pad)*3.6-LOOP:.2f}s'   # when the light reaches x
    z=8 if phone else 10;x=pad;cols={}
    for c in f'{tot:,}':
        if c==',':cols.setdefault(x,[]).append((4*z,2*z));x+=2*z;continue
        for k in range(3):
            for r in range(5):
                if GL[int(c)][r]&(4>>k):cols.setdefault(x+k*z,[]).append((r*z,z))
        x+=4*z
    num=''.join(f'<path class="d" style="{at(X)}" d="{"".join(f"M{X} {pad+y}h{z}v{h}h-{z}z" for y,h in v)}"/>' for X,v in cols.items());numR=x
    yl=pad+5*z+(25 if phone else 27)
    if phone:top0=yl+38;H=92
    else:top0=pad;H=214
    y0=top0;base=y0+H;V=W[f0:];peak=max(V);n=4 if not phone else 3;q=4;step=(w-2*pad)/(weeks*n)
    def val(u):
        u=max(0,min(weeks-1,u));i=min(weeks-2,int(u));t=u-i;t=t*t*(3-2*t);return V[i]+(V[i+1]-V[i])*t
    sh=[(val((i+.5)/n-.5)/peak)**.6 for i in range(weeks*n)]
    Hc=H-4
    if not phone:   # keep the curve clear of the words on the left, wherever the peak moves
        left=max([v for i,v in enumerate(sh) if pad+i*step<430] or [0]);Hc=min(Hc,(base-yl-40)/max(left,.01))
    for k in range(5 if not phone else 3):
        g=base-(H-4)*k/(4 if not phone else 2);o.append(f'<path d="M{pad if (phone or g>yl+34) else 470} {g:.0f}H{w-pad}" stroke="{GRID}"/>')
    # the curve: dithered pixels that thin out toward the ground
    fill={};edge='';lit=[];tops=[]
    for i,v in enumerate(sh):
        h=round(v*Hc/q)*q;X=pad+i*step
        tops.append(h)
        for j in range(1,h//q):
            a=1-j*q/max(h,60);lv=int(max(.1,a)**1.25*5+BAYER[(j%4)*4+i%4]/16)
            if lv>0:fill.setdefault(min(lv,5),[]).append(f'M{X:.1f} {base-h+j*q}h{step+.2:.1f}v{q}h-{step+.2:.1f}z')
        if h:edge+=f'M{X:.1f} {base-h}h{step+.2:.1f}v{q}h-{step+.2:.1f}z'
    for lv,p in sorted(fill.items()):o.append(f'<path d="{"".join(p)}" fill="{TEAL}" opacity="{lv*.13:.2f}"/>')
    o.append(f'<path d="{edge}" fill="{TEAL}"/>')
    for c in range(weeks):
        b=''.join(f'M{pad+i*step:.1f} {base-tops[i]}h{step+.2:.1f}v{tops[i]}h-{step+.2:.1f}z' for i in range(c*n,c*n+n) if tops[i])
        if b:o.append(f'<path class="b" style="{at(pad+c*P)}" d="{b}" fill="url(#l)"/>')
    # sparks lift off the busiest weeks
    hot=sorted(range(len(sh)),key=lambda i:-sh[i])[:max(8,len(sh)//7)]
    for k in range(7 if phone else 14):
        i=random.choice(hot);h=tops[i]*random.uniform(.55,1)
        o.append(f'<path class="k" style="--d:{-random.uniform(0,6):.2f}s;--t:{random.uniform(3.2,6):.1f}s" d="M{pad+i*step:.1f} {base-h:.0f}h3v3h-3z" fill="{random.choice([TEAL,"#8ff5e9",WHITE])}"/>')
    y1=base+14
    # the best day, tied to its own square
    bc=wk(best)-f0;bx=pad+bc*P+cell/2;callout=not phone and bx>600
    if callout:
        o.append(f'<path d="M{bx:.1f} {pad}V{y1+((best.weekday()+1)%7)*P:.1f}" stroke="{AMBER}" stroke-dasharray="4 4" opacity=".75"/>')
        T(bx-10,pad+10,f'{D[best][0]} on {fmt(best)}',AMBER,13,1,1);T(bx-10,pad+27,'best day',MUTED,13,0,1)
    o.append(f'<g fill="{WHITE}" shape-rendering="crispEdges">{num}</g>')
    if phone:T(pad,yl,'contributions in the last year',TEXT,14);T(pad,yl+19,f'{active} active days',BLUE,14);T(w-pad,yl+19,f'best {D[best][0]}, {fmt(best)}',AMBER,14,0,1)
    else:T(pad,yl,'contributions in the last year',TEXT,13,1);T(pad,yl+18,f'{active} active days',BLUE,13)
    empty={}
    for d in days:
        c=wk(d)-f0
        if c<0:continue
        if not D[d][1] and d!=days[-1]:empty.setdefault(c,[]).append(f'M{pad+c*P:.1f} {y1+(d.weekday()+1)%7*P:.1f}h{cell:.1f}v{cell:.1f}h-{cell:.1f}z');continue
        r=(d.weekday()+1)%7;l=D[d][1];X=pad+c*P;k=f'c l{l}';st=at(X+r*7)
        if d==best:k='c p'
        if l>1 or(l==1 and random.random()<.3):k+=' t';st+=f';--e:{-random.uniform(0,7):.2f}s;--u:{random.uniform(1.6,4.4):.1f}s'
        if d==days[-1]:k+=' n'
        o.append(f'<rect x="{X:.1f}" y="{y1+r*P:.1f}" width="{cell:.1f}" height="{cell:.1f}" class="{k}" style="{st}"/>')
    for c,v in empty.items():o.append(f'<path class="c l0" style="{at(pad+c*P)}" d="{"".join(v)}"/>')
    y2=y1+7*P+13;lx=-99;last=None
    for c in range(weeks):
        d=start+dt.timedelta(7*(c+f0)+6);X=pad+c*P
        if d.month!=last and d.day<=7 and X-lx>34 and X<w-pad-30:T(X,y2,f'{d:%b}',MUTED,13 if phone else 12);lx=X
        last=d.month
    h=round(y2+pad-8)
    css=font+'text{font-family:G,ui-monospace,Menlo,monospace;letter-spacing:-.045em}'+''.join(f'.l{i}{{--y:{RAMP[i]};--x:{LIT[i]}}}' for i in range(5))+f'''.p{{--y:{AMBER};--x:#fff}}.d{{--y:#fff;--x:#6fc3ff}}.c,.d{{fill:var(--y)}}
@keyframes s{{1.5%{{fill:var(--x)}}9%,to{{fill:var(--y)}}}}@keyframes b{{0%{{opacity:0}}1.5%{{opacity:.9}}9%,to{{opacity:0}}}}@keyframes t{{0%,to{{opacity:1}}45%{{opacity:.42}}60%{{opacity:.95}}75%{{opacity:.6}}}}
@keyframes k{{0%{{transform:none;opacity:0}}12%{{opacity:.95}}to{{transform:translateY(-46px);opacity:0}}}}@keyframes n{{50%{{opacity:.25}}}}
.c,.d{{animation:s {LOOP}s linear var(--d) infinite}}.b{{opacity:0;animation:b {LOOP}s linear var(--d) infinite}}.k{{opacity:0;animation:k var(--t) linear var(--d) infinite}}
.t{{animation:s {LOOP}s linear var(--d) infinite,t var(--u) linear var(--e) infinite}}.n{{animation:s {LOOP}s linear var(--d) infinite,n 1.6s steps(5) infinite}}'''
    label=f'{tot:,} contributions in the last year, on {active} days. Best day {D[best][0]}, on {fmt(best)}.'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><style>{css}</style><defs><linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#d9fffa"/><stop offset="1" stop-color="{TEAL}" stop-opacity=".1"/></linearGradient></defs><rect width="{w}" height="{h}" rx="6" fill="{PANEL}"/>{"".join(o)}</svg>'
for name,a in(('activity.svg',(900,28,N,0)),('activity-phone.svg',(390,20,26,1))):
    v=draw(*a);(OUT/name).write_text(v);print(name,len(v)//1000,'KB')
    # Safari reads a reduced-motion rule inside a picture as always on, so the still version is its own file
    (OUT/name.replace('.svg','-still.svg')).write_text(v.replace('</style>','*{animation:none!important}</style>'))
