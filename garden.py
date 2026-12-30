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
def draw(rows,tag):
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 148" width="1440" height="444" shape-rendering="crispEdges">','<title>'+tag+' · '+', '.join(f'{m} {n}' for m,n in rows)+'</title>']
    def box(x,y,w,h,c):s.append(f'<path fill="#{c}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')
    def label(x,y,t,size=7):s.append(f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" font-weight="bold" fill="#354534" text-anchor="middle" shape-rendering="auto">{t}</text>')
    for i,c in enumerate(['f6c7a9','facfaf','fdd7b8','ffdfc3','ffe6ce','fff0d8']):box(0,i*18,480,18,c)
    for i in range(-19,20):
        w=int(math.sqrt(380-i*i));box(370-w,38+i,w*2,1,'fff6c9')
    for x,y in [(10,29),(190,44),(345,49),(408,20),(90,14)]:
        for a,b,w,h in [(0,0,52,2),(9,-3,29,4),(15,-6,14,4),(44,5,16,1)]:box(x+a,y+b,w,h,'ffefd6')
    for x,y in [(81,33),(301,24),(326,39),(169,19),(33,52),(458,43)]:
        box(x-2,y,5,1,'fffbed');box(x,y-2,1,5,'fffbed')
    for j,c in enumerate(['edb69e','d7ad93','b0ac81','8b996b']):
        for x in range(0,480,3):
            y=int(69+10*j+7*math.sin(x/29+j*2)+4*math.cos(x/13+j)+2*math.sin(x*2))
            box(x,y,3,110-y,c)
    box(0,109,480,39,'fff2df')
    box(0,108,480,3,'694e39')
    box(0,106,480,2,'b77950')
    for x in range(0,480,4):box(x,104-x%3,4,3+x%3,['5b703e','86984c','b0ad59'][x%3])
    def leaf(x,y,d,c):
        for i,dy in enumerate([0,-1,-2,-2,-1,0,2]):box(x+d*i*2,y+dy,2,[1,2,3,4,3,2,1][i],c)
    def stalk(x,h,d):
        y=105-h
        box(x-2,y,5,h,'294e38');box(x-1,y+1,3,h-1,'568144');box(x,y+1,1,h-1,'b8c363')
        for i in range(y+6,102,11):
            box(x-3,i,7,2,'354c2b');box(x-2,i,5,1,'c1c877')
        for i in range(y+4,100,17):
            leaf(x,i,d,'2c593b');leaf(x,i-3,-d,'436936');leaf(x,i-5,d,'70923c');d=-d
    for i,(m,n) in enumerate(rows):
        x=31+i*38
        if n:
            h=min(86,round(10+12*math.log2(n+1)))
            if n>=5:stalk(x-6,h*2//3,-1)
            if n>=15:stalk(x+6,h//2,1)
            stalk(x,h,1 if i%2 else -1)
            if n>=25:
                box(x-1,105-h+7,9,1,'633a33');box(x+6,112-h,1,5,'633a33');box(x+4,116-h,5,8,'b74b3c');box(x+5,117-h,3,5,'ff9472')
        else:box(x-3,101,6,3,'655640');box(x-2,100,4,2,'e3b889')
        label(x,121,m);label(x,131,n,8)
    label(240,143,tag,6)
    return ''.join(s)+'</svg>'
if __name__=='__main__':
    if '--demo' in sys.argv:
        Path('demo.svg').write_text(draw(list(zip(month_abbr[1:],[0,1,3,9,4,0,14,22,6,1,11,32])),'SAMPLE DATA  /  MONTHLY CONTRIBUTIONS'))
    else:
        now=datetime.now(timezone.utc)
        out=draw(months(now,fetch()),'GITHUB CONTRIBUTIONS  /  THROUGH '+now.strftime('%d %b %Y').upper()+' UTC')
        Path('garden.svg').write_text(out)
