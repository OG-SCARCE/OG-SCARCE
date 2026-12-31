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

def project_links(names):
    directory=ASSETS/'projects'
    directory.mkdir(exist_ok=True)
    font=re.search(r'@font-face\{font-family:S;[^}]+\}',(ASSETS/'hero.svg').read_text())[0]
    icons=[
        'M20 3L35 9V19Q35 30 20 38Q5 30 5 19V9ZM13 20L18 25 28 14',
        'M15 18L23 10Q34 0 38 14L29 24H24M26 22L17 32Q5 42 3 26L11 17H16M12 28L28 12',
        'M12 10L2 20 12 30M28 10L38 20 28 30M24 4L16 36',
        'M3 8H37V33H3ZM3 15H37M9 21H18V28H9ZM23 21H31M23 27H30',
        'M4 21V18A16 16 0 0 1 36 18V21M4 20H10V33H4ZM30 20H36V33H30ZM16 18V26M23 13V30',
        'M29 3L8 23 20 36H32M17 25H37','M3 7H18Q20 9 20 13Q20 7 25 7H37V31H26L20 35 14 31H3ZM20 13V35',
        'M20 2L38 20 20 38 2 20ZM16 15Q19 9 25 15T20 24M20 28V29',
        'M20 2Q40 20 20 37Q0 20 20 2ZM20 17V39',
        'M2 14L20 5 38 14 20 23ZM9 19V29Q20 36 31 29V19M37 15V29',
        'M20 2L36 11V29L20 38 4 29V11ZM4 11L20 20 36 11M20 20V38',
        'M3 10H16L20 15H37V34H3ZM16 25H26M21 20V30']
    colors=['#56dbff','#ab9cff','#57e2be','#ffb863','#65e782','#ffb863']
    links=[]
    for idx,(slug,title) in enumerate(names):
        color=colors[idx%len(colors)]
        path=icons[min(idx,11)]
        title=html.escape(title)
        size=min(29, 505/max(1,len(title)))
        file='all.svg' if not slug else 'repo-'+slug+'.svg'
        svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="490" height="84" viewBox="0 0 490 84">
<style>{font}text{{font-family:S,sans-serif;fill:#e0eeff}}@media(prefers-color-scheme:light){{text{{fill:#123555}}}}@media(prefers-reduced-motion:no-preference){{.arrow{{animation:nudge 6s {idx*0.28:.2f}s infinite}}@keyframes nudge{{10%{{transform:translate(4px,-4px)}}0%,20%,100%{{transform:none}}}}}}</style>
<path d="M21 81H471" stroke="#30506d" opacity=".55"/>
<g fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
<path transform="translate(23 20)" d="{path}"/><path class="arrow" d="M441 50L460 31M442 31H460V49"/></g>
<text x="82" y="50" font-size="{size}">{title}</text></svg>"""
        (directory/file).write_text(svg)
        url=ROOT+'/'+slug if slug else ROOT+'?tab=repositories'
        links.append(f'<a href="{url}"><img src="assets/projects/{file}" width="49%" alt="{title}"/></a>')
    return '<p align="center">\n'+'<br/>\n'.join(' '.join(links[i:i+2]) for i in range(0,len(links),2))+'\n</p>'

def catalog(repos):
    featured={'ONSLAUGHT','CAMPUS-SYNC','ESPORTS-TOURNAMENT-MANAGEMENT-SYSTEM','SMART-ROAD-STUD-WEBSITE'}
    groups={'Apps & tools':['THREAT-LENS','CHAIN-PROOF','CODE-REFINE','PORTFOLIO','SPOTIFY-CLONE'],
            'Practice':['LEETCODE','PROGRAMMING-JOURNEY','SECTION-48-PROBLEM-DRIVEN-PROGRAMMING'],
            'Workshops & design':['CIPHERSCHOOL-MONGODB-WORKSHOP','SHADOW-FOX-INTERNSHIP','SOLIDWORKS']}
    aliases={'CIPHERSCHOOL-MONGODB-WORKSHOP':'MongoDB Workshop','SECTION-48-PROBLEM-DRIVEN-PROGRAMMING':'Section 48 PDP','SOLIDWORKS':'SolidWorks Drone','LEETCODE':'LeetCode','SHADOW-FOX-INTERNSHIP':'ShadowFox Internship'}
    remaining=set(repos)-featured-{USER}
    groups['More projects']=sorted(remaining.difference(*groups.values()))
    items=[(name,aliases.get(name,name.replace('-',' ').title()))
           for group in groups.values() for name in group if name in remaining]
    items.append(('', 'All repositories'))
    rows=['<!-- catalog:start -->',project_links(items),'<!-- catalog:end -->']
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
    weeks=defaultdict(int)
    for day,_,n in days:
        ix=(day-days[0][0]).days+(days[0][0].weekday()+1)%7
        weeks[ix//7]+=n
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
