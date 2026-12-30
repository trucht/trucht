from datetime import datetime,timezone
from pathlib import Path
import json,os,urllib.request,sys,math
from calendar import month_abbr
def fetch():
    query='query($who:String!){user(login:$who){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables={'who':os.environ['OWNER']})).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as r: data=json.load(r)
    if data.get('errors'):raise RuntimeError('GitHub query failed')
    return {d['date']:d['contributionCount'] for w in data['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
def months(now,days):
    last=now.year*12+now.month-1
    keys=[f'{i//12}-{i%12+1:02}' for i in range(last-11,last+1)]
    if not all(k+'-01' in days for k in keys):raise ValueError('Incomplete calendar')
    return [(month_abbr[int(k[-2:])],sum(v for d,v in days.items() if d.startswith(k))) for k in keys]

LIGHT = 'faf4e6 f3b889 e3e5cf b6bf94 395c47 709464 273f36 b54139 fffdf0'.split()
DARK = '182d31 f8e4b1 294447 47635b 8ac4a1 bbd79a f5ecd7 f37f70 ffe08e'.split()


SKY_STYLE = """
.cloud{fill:#fffef6}.shade{fill:#e4cba5}.night{display:none}
@media(prefers-color-scheme:dark){
.cloud{fill:#486167}.shade{fill:#678084}.day{display:none}.night{display:inline}}
@media(prefers-reduced-motion:no-preference){
.drift{animation:float 22s linear infinite alternate}
.day{animation:fly 14s ease-in-out infinite alternate}
.wings{animation:flap 1.3s ease-in-out infinite alternate}
.meteor{animation:streak 18s linear infinite}}
@keyframes float{to{transform:translateX(19px)}}
@keyframes fly{to{transform:translate(-60px,-6px)}}
@keyframes flap{to{transform:translateY(10px) scaleY(-.6)}}
@keyframes streak{0%,85%,92%,100%{opacity:0}86%{opacity:1}92%,100%{transform:translate(-74px,32px)}}
"""

def sky(s):
    for x,y,k in [(15,31,1),(211,18,.74),(465,38,.66)]:
        s.append(f'<g transform="translate({x} {y}) scale({k})"><g class="drift">'
                 '<path class="shade" opacity=".4" d="M4 1h71v3H4zm55 6h23v2H59z"/>'
                 '<path class="cloud" d="M0 1v-2h12v-3h9v-4h6v-4h15v3h6v5h12v3h10v2Z"/>'
                 '<path class="shade" opacity=".54" d="M27 -12h15v2H27zM21 -8h6v2h-6zM12 -4h9v2h-9z"/></g></g>')
    s.append('<g class="day">')
    for x,y,k in [(339,30,1),(369,20,.75)]:
        s.append(f'<g transform="translate({x} {y}) scale({k})"><g class="wings">'
                 '<path class="c4" d="M0 0h5v2h3v2h2V2h3V0h5v1h-4v2h-2v2h-2v2H8V5H6V3H4V1H0Z"/></g></g>')
    s.append('</g><g class="night"><g opacity="0" class="meteor"><path class="c1" d="M366 12l23 -9 -21 11h-3v-2Z"/></g></g>')


def draw(rows, tag):
    peak = max(n for _, n in rows)
    best = max(range(len(rows)), key=lambda i: (rows[i][1], i))
    summary = ', '.join(f'{m} {n}' for m,n in rows)
    def palette(colors):
        return ''.join(f'.c{i}{{fill:#{c}}}' for i,c in enumerate(colors))

    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 158" width="1500" height="395">',
         f'<title>{tag} · {summary}</title><style>', palette(LIGHT),
         '@media(prefers-color-scheme:dark){',palette(DARK),'}',
         '@media(prefers-reduced-motion:no-preference){',
         '.leaf{transform-box:fill-box;transform-origin:center;animation:sway 5s ease-in-out infinite alternate}',
         '.spark{animation:glow 3s ease-in-out infinite alternate}}',
         '@keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}',
         '@keyframes glow{from{opacity:.18}to{opacity:1}}',
         SKY_STYLE, '</style><g shape-rendering="crispEdges">']
    def box(x,y,w,h,c):
        s.append(f'<path class="c{c}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')
    def label(x,y,t,size):
        s.append(f'<text x="{x}" y="{y}" class="c6" text-anchor="middle" font-family="monospace" font-size="{size}">{t}</text>')

    box(0,0,600,158,0)
    
    for y in range(-16,17,2):
        w=round(math.sqrt(273-y*y))
        box(455-w,35+y,2*w,3,1)
    sky(s)
    for x in range(0,600,4):
        y=round(79+9*math.sin(x/44)+5*math.sin(x/17)+2*math.cos(x/8))
        box(x,y,min(5,600-x),110-y,2)
    box(0,108,600,2,3)
    for i,(x,y) in enumerate([(51,71),(164,89),(253,76),(390,80),(540,53)]):
        s.append(f'<g class="night spark" style="animation-delay:-{i*.7}s">')
        box(x-2,y,5,1,8)
        box(x,y-2,1,5,8)
        s.append('</g>')

    for i,(m,n) in enumerate(rows):
        x=36+48*i
        if not n:
            box(x-2,105,5,3,5)
            continue
        top=108-round(8+79*math.sqrt(n/peak))
        box(x-1,top,3,108-top,4)
        box(x,top,1,108-top,5)
        for y in range(103,top,-15):
            box(x-2,y,5,1,4)
        for j in range(2+int(n>=peak*.32)):
            side=1 if (i+j)%2 else -1
            y=top+3+j*min(12,(104-top)//3)
            s.append(f'<g transform="translate({x} {y}) scale({side} 1)"><g class="leaf" style="animation-delay:-{(i+j)%5}s">')
            for k in range(6):
                box(k*2,-k,2,1,4)
            for a,b,d,c in [(5,-3,1,4),(9,-6,-1,5),(10,-5,1,5)]:
                for k,v in enumerate([0,0,1,2,3]):
                    box(a+2*k,b+d*v,2,[1,2,3,2,1][k],c)
            s.append('</g></g>')
        if i==best:
            box(x+5,top,1,8,7)
            box(x+3,top+7,6,10,7)
            box(x+5,top+9,2,2,0)
    s.append('</g>')
    for i,(m,n) in enumerate(rows):
        label(36+48*i,124,m,10)
        label(36+48*i,138,n,10)
    label(300,152,tag,7)
    return ''.join(s)+'</svg>'


if __name__=='__main__':
    now=datetime.now(timezone.utc)
    Path('garden.svg').write_text(draw(months(now,fetch()),now.strftime('%d %b %Y UTC')))


