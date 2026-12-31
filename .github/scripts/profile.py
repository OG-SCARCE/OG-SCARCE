"""Build public-only profile snapshots with Python and curl."""
import datetime, html, json, re, subprocess
from pathlib import Path
from collections import defaultdict

USER = 'OG-SCARCE'
ROOT = 'https://github.com/' + USER
API = 'https://api.github.com/users/' + USER
ASSETS = Path('assets')

def get(url):
    return subprocess.check_output([
        'curl', '-fsSL', '--retry', '3', '--retry-all-errors', '--max-time', '25', url
    ], text=True)

def gather():
    profile = json.loads(get(API))
    repos = []
    for page in range(1, profile['public_repos']//100+2):
        batch = json.loads(get(f'{API}/repos?type=owner&per_page=100&page={page}'))
        repos.extend(batch)
        if len(batch)<100:
            break
    return profile, repos, get('https://github.com/users/'+USER+'/contributions')

def label(x,y,text,size=21,color='#a0c8e6'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="middle">{html.escape(str(text))}</text>'

def save(name,h,body,css=''):
    font=re.search(r'@font-face\{font-family:M;[^}]+\}',(ASSETS/'levels.svg').read_text())[0]
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" width="1000" height="{h}">
<style>{font}text{{font-family:M,monospace}}@media(prefers-color-scheme:light){{text{{fill:#123555}}}}@media(prefers-reduced-motion:no-preference){{{css}}}</style>
{body}</svg>"""
    (ASSETS/(name+'.svg')).write_text(svg)

def catalog(repos):
    featured={'ONSLAUGHT','CAMPUS-SYNC','ESPORTS-TOURNAMENT-MANAGEMENT-SYSTEM','SMART-ROAD-STUD-WEBSITE'}
    groups={'Apps & tools':['THREAT-LENS','CHAIN-PROOF','CODE-REFINE','PORTFOLIO','SPOTIFY-CLONE'],
            'Practice':['LEETCODE','PROGRAMMING-JOURNEY','SECTION-48-PROBLEM-DRIVEN-PROGRAMMING'],
            'Workshops & design':['CIPHERSCHOOL-MONGODB-WORKSHOP','SHADOW-FOX-INTERNSHIP','SOLIDWORKS']}
    aliases={'CIPHERSCHOOL-MONGODB-WORKSHOP':'MongoDB Workshop','SECTION-48-PROBLEM-DRIVEN-PROGRAMMING':'Section 48 PDP','SOLIDWORKS':'SolidWorks Drone','LEETCODE':'LeetCode','SHADOW-FOX-INTERNSHIP':'ShadowFox Internship'}
    remaining=set(repos)-featured-{USER}
    groups['More projects']=sorted(remaining.difference(*groups.values()))
    rows=['<!-- catalog:start -->','**More public projects**']
    for category,names in groups.items():
        links=[]
        for name in names:
            if name in remaining:
                title=aliases.get(name,name.replace('-',' ').title())
                links.append(f'<a href="{ROOT}/{name}">{html.escape(title)}</a>')
        if links:
            rows.append('<strong>'+html.escape(category)+'</strong> &nbsp; '+' · '.join(links))
    rows.extend([f'[Browse all public repositories]({ROOT}?tab=repositories)','<!-- catalog:end -->'])
    p=Path('README.md')
    updated,n=re.subn('<!-- catalog:start -->.*?<!-- catalog:end -->','\n\n'.join(rows),p.read_text(),flags=re.S)
    assert n==1
    p.write_text(updated)

def build(profile,repos,calendar):
    names={r['name'] for r in repos if not r['private'] and r['owner']['login']==USER}
    assert len(names)==profile['public_repos'] and USER in names
    cells=re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)" data-level="(\d)"',calendar)
    counts=dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contribution',calendar))
    assert len(cells)>=360 and all(id in counts for _,id,_ in cells)
    days=sorted((datetime.date.fromisoformat(date),int(level),int(counts[id].replace('No','0').replace(',',''))) for date,id,level in cells)[-365:]
    catalog(names)
    metrics=[('PUBLIC REPOS',len(names)),('STARS',sum(r['stargazers_count'] for r in repos)),('ACTIVE DAYS',sum(n>0 for _,_,n in days)),('CONTRIBUTIONS',sum(n for _,_,n in days))]
    cups=''
    for i,(title,value) in enumerate(metrics):
        x=125+i*250
        color=['#55dbea','#f3be62','#ae98ff','#65d9ab'][i]
        cups+=f'''<g transform="translate({x} 48)" stroke="{color}" stroke-width="4" stroke-linejoin="round" fill="none">
<path d="M-22 -20H-37Q-37 1 -18 6M22 -20H37Q37 1 18 6M0 14V28M-16 28H16"/>
<path d="M-22 -26H22Q22 14 0 14Q-22 14 -22 -26Z" fill="{color}" fill-opacity=".2"/>
<path fill="{color}" stroke="none" d="M0 -19L4 -11L12 -10L6 -4L7 4L0 0L-7 4L-6 -4L-12 -10L-4 -11Z"/>
<path class="spark" style="animation-delay:-{i*1.5}s" d="M33 -37v14m-7 -7h14"/></g>'''
        cups+=label(x,127,f'{value:,}',40,'#e1f7ff')+label(x,162,title,22,color)
    cups+=label(500,209,f"GitHub  /  Activity over 365 days ending {days[-1][0]}",20)
    save('trophies',225,cups,'.spark{animation:glint 6s infinite}@keyframes glint{0%,26%,100%{opacity:.1}12%{opacity:1}}')
    palette=['#16283e','#184e81','#247aff','#2dbbdf','#76ffec']
    grid=''
    weeks=defaultdict(int)
    for day,level,n in days:
        ix=(day-days[0][0]).days+(days[0][0].weekday()+1)%7
        w,y=divmod(ix,7)
        weeks[w]+=n
        grid+=f'<rect x="{20+18*w}" y="{10+18*y}" width="15" height="15" rx="3" fill="{palette[level]}"/>'
    trail='M28 18'+''.join(('H964' if i%2==0 else 'H28')+('v18' if i<6 else '') for i in range(7))
    grid+=f'<path d="{trail}" class="snake" fill="none" stroke="#bd91ff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="94 6600"/>'
    save('contributions',150,grid,'.snake{animation:travel 30s linear infinite}@keyframes travel{to{stroke-dashoffset:-6694}}')
    city=''
    for w,n in weeks.items():
        h=5+round(132*n/max(1,max(weeks.values())))
        x=22+18*w
        city+=f'<g transform="translate({x} 197)"><path fill="#1859ab" d="M0 0v-{h}l10 -4V-4Z"/><path fill="#123463" d="M10 -4l6 3v-{h}l-6 -3Z"/><path fill="#64dcff" d="M0 -{h}l10 -4 6 3 -10 4Z"/></g>'
    city+='<g class="ship" transform="translate(30 30)"><path fill="#65edff" d="M0 -11L40 1 0 12 9 1Z"/><path fill="#3876ef" d="M5 -6L-20 1 5 7Z"/><path class="beam" stroke="#93f4ff" stroke-width="3" d="M24 9v90"/></g>'
    city+=label(500,236,'WEEKLY CONTRIBUTIONS   /   LAST 365 DAYS',19)
    save('skyline',248,city,'.ship{animation:fly 15s linear infinite}.beam{animation:fire 1.2s infinite}@keyframes fly{from{transform:translate(-45px,32px)}to{transform:translate(1040px,32px)}}@keyframes fire{0%,10%,100%{opacity:0}5%{opacity:.8}}')
if __name__=='__main__':
    build(*gather())
