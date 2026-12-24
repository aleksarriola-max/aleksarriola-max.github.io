#!/usr/bin/env python3
"""Find public repos flagged for the portfolio (GitHub topic "portfolio") that are new or changed.
A repo describes itself in portfolio.json; without one, a draft is made from its description.
Writes portfolio/projects/<slug>.json and outputs the slugs that need review."""
import json, os, re, subprocess, urllib.request
ME='aleksarriola-max'; SELF=ME+'.github.io'
# already written by hand in assets/js/portfolio-data.js
HAND={'tallyhound','missionmind','pitmind','matchmind','adaptive-funding-engine','deepbook-market-os','opsflow'}
KEEP=('title','kicker','kicker_es','summary','summary_es','cats','tags','live','links','how','note','date','tour')
def get(u):
    h={'User-Agent':'portfolio-sync'}
    if u.startswith('https://api.github.com/') and os.getenv('GITHUB_TOKEN'): h['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=30) as r: return json.loads(r.read().decode())
def asked(slug):
    """The draft already waiting for a reply, so nobody is asked twice about the same version."""
    r=subprocess.run(['git','show',f'refs/remotes/origin/portfolio/review:portfolio/projects/{slug}.json'],capture_output=True,text=True)
    return json.loads(r.stdout) if r.returncode==0 else None
def main():
    subprocess.run(['git','fetch','-q','--depth','1','origin','portfolio/review:refs/remotes/origin/portfolio/review'],capture_output=True)
    known={}
    for f in os.listdir('portfolio/projects'):
        if f.endswith('.json'):
            p=json.load(open('portfolio/projects/'+f,encoding='utf-8'));known[(p.get('repo') or '').lower()]=p
    new=[];pending=[]
    for r in get(f'https://api.github.com/users/{ME}/repos?per_page=100&type=owner'):
        n=r['name']
        if r['private'] or r['fork'] or r['archived'] or n in (SELF,ME) or n.lower() in HAND or 'portfolio' not in r.get('topics',[]): continue
        try: own=get(f'https://raw.githubusercontent.com/{ME}/{n}/{r["default_branch"]}/portfolio.json')
        except Exception: own=None
        old=known.get(n.lower())
        if old and not isinstance(own,dict): continue
        p=dict(old or {})
        p.setdefault('slug',re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-'));p.setdefault('repo',n)
        p.setdefault('title',n.replace('-',' ').title());p.setdefault('kicker',(r.get('language') or 'New')+' project')
        p.setdefault('summary',r.get('description') or '');p.setdefault('date',r['created_at'][:10])
        p.setdefault('tags',[t for t in r['topics'] if t!='portfolio'][:5])
        if (r.get('homepage') or '').startswith('https://'): p.setdefault('live',r['homepage'])
        if isinstance(own,dict): p.update({k:own[k] for k in KEEP if k in own})
        if not p['summary']: print(f'::warning::{n} is flagged but has no description or portfolio.json');continue
        if not p.get('live') and not p.get('tour'): p['tour']={'url':'repo:'+n}
        if p!=old:
            json.dump(p,open(f'portfolio/projects/{p["slug"]}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
            (pending if asked(p['slug'])==p else new).append(p['slug'])
    if new: new+=pending
    else:   # only drafts you were already asked about: leave everything as it was
        subprocess.run(['git','checkout','-q','--','portfolio/projects']);subprocess.run(['git','clean','-fdq','portfolio/projects'])
    with open(os.getenv('GITHUB_OUTPUT','/dev/stdout'),'a') as o: o.write('slugs='+' '.join(new)+'\n')
if __name__=='__main__': main()
