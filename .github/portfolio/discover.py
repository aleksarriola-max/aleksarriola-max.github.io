#!/usr/bin/env python3
"""Find public repos flagged for the portfolio (GitHub topic "portfolio") that are new or changed.
A repo describes itself in portfolio.json; without one, a draft is made from its description.
Writes portfolio/projects/<slug>.json and outputs the slugs that need review."""
import json, os, re, subprocess, urllib.request
ME='aleksarriola-max'; SELF=ME+'.github.io'
# already written by hand in assets/js/portfolio-data.js
HAND={'tallyhound','missionmind','pitmind','matchmind','adaptive-funding-engine','deepbook-market-os','opsflow'}
KEEP=('title','kicker','kicker_es','summary','summary_es','cats','tags','tools','live','links','how','note','date','tour')
def get(u):
    h={'User-Agent':'portfolio-sync'}
    if u.startswith('https://api.github.com/') and os.getenv('GITHUB_TOKEN'): h['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=30) as r: return json.loads(r.read().decode())
def readme(n,branch):
    """What the project's own README says: its real title, first paragraph, and up to four steps or features."""
    try:
        with urllib.request.urlopen(f'https://raw.githubusercontent.com/{ME}/{n}/{branch}/README.md',timeout=30) as r: t=r.read().decode('utf-8','replace')
    except Exception: return {}
    return parse(t)
def parse(t):
    t=re.sub(r'```.*?```|<!--.*?-->','',t,flags=re.S);clean=lambda s:re.sub(r'\s+',' ',re.sub(r'!\[[^\]]*\]\([^)]*\)|<[^>]+>|[*_`]','',re.sub(r'(?<!!)\[([^\]]+)\]\([^)]*\)',r'\1',s))).strip()
    o={};m=re.search(r'^#\s+(.+)$',t,re.M)
    if m: o['title']=re.split(r'\s*[:|–—]\s',clean(m[1]))[0][:40]
    for b in re.split(r'\n\s*\n',t[m.end():] if m else t):
        b=clean(b)
        if len(b)>40 and not re.match(r'[#>|\-+\d]',b): o['summary']=b if len(b)<330 else re.match(r'.{0,320}[.!?](?=\s|$)|.{0,300}',b)[0]; break
    for h,body in re.findall(r'^##+[ \t]+([^\n]+)\n(.*?)(?=^##? |\Z)',t,re.M|re.S):
        if re.search(r'how|feature|what it (does|can)|c[oó]mo|qu[eé] hace',h,re.I):
            l=[clean(x) for x in re.findall(r'^\s*(?:[-*+]|\d+[.)])\s+(.+)$',body,re.M)];l=[x for x in l if 12<len(x)<160][:4]
            if len(l)>1: o['how']=l; break
    return o
NICE={'javascript':'JavaScript','typescript':'TypeScript','ai':'AI','html':'HTML','css':'CSS','ios':'iOS','api':'API','sql':'SQL','llm':'LLM','nextjs':'Next.js','fintech':'Fintech'}
nice=lambda s:NICE.get(s.lower(),s.replace('-',' ').capitalize())
# what a repo builds with, read from its own files; names match the list in assets/js/skills.js
USES={'react':'React','next':'Next.js','typescript':'TypeScript','vite':'Vite','tailwindcss':'Tailwind CSS','express':'Express','three':'Three.js','gsap':'GSAP','@supabase/supabase-js':'Supabase','convex':'Convex','posthog-js':'PostHog','leaflet':'OpenStreetMap','vitest':'Vitest','playwright':'Playwright','axe-core':'axe','tesseract.js':'Tesseract','@mysten/sui':'Sui','@anthropic-ai/sdk':'Claude','wrangler':'Cloudflare',
 'streamlit':'Streamlit','fastapi':'FastAPI','pytest':'pytest','scikit-learn':'scikit-learn','xgboost':'XGBoost','onnxruntime':'ONNX Runtime','docling':'Docling','supabase':'Supabase','anthropic':'Claude','ollama':'Ollama','fastf1':'FastF1 + OpenF1','ortools':'Google OR-Tools','openpyxl':'Excel'}
def tools(n,branch):
    try: files=[f['path'] for f in get(f'https://api.github.com/repos/{ME}/{n}/git/trees/{branch}?recursive=1')['tree'] if f['type']=='blob']
    except Exception: return []
    files=[f for f in files if not re.search(r'(^|/)(node_modules|vendor|\.agents|\.claude)/',f)];o=['GitHub'];deps=set()
    def raw(f):
        with urllib.request.urlopen(f'https://raw.githubusercontent.com/{ME}/{n}/{branch}/{f}',timeout=30) as r: return r.read().decode('utf-8','replace')
    for f in [f for f in files if f.count('/')<3 and re.search(r'(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml)$',f)][:8]:
        try:
            t=raw(f)
            if f.endswith('.json'): j=json.loads(t);deps|=set(j.get('dependencies') or {})|set(j.get('devDependencies') or {})
            else: deps|={x.lower() for x in re.findall(r'^[\s"\']*([A-Za-z0-9_.-]+)',t,re.M)}
        except Exception: pass
    o+=[v for k,v in USES.items() if k in deps]
    for pat,name in ((r'\.py$','Python'),(r'\.jsx?$','JavaScript'),(r'\.sql$','SQL'),(r'\.move$','Move'),(r'(^|/)vercel\.json$','Vercel'),(r'(^|/)wrangler\.(toml|jsonc?)$','Cloudflare'),(r'(^|/)render\.yaml$','Render'),(r'(^|/)Dockerfile$','Docker'),(r'^\.github/workflows/','GitHub Actions'),(r'(^|/)blender/.*\.py$','Blender')):
        if any(re.search(pat,f) for f in files): o.append(name)
    return list(dict.fromkeys(o))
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
        d=readme(n,r['default_branch']) if not old else {}
        lang=r.get('language') or '';tags=[nice(t) for t in r['topics'] if t!='portfolio'];tags+=[lang] if lang and lang not in tags else []
        p.setdefault('title',d.get('title') or n.replace('-',' ').title());p.setdefault('kicker',' · '.join(tags[:3]) or 'New project')
        s=(r.get('description') or '').strip();s+='.' if s and s[-1] not in '.!?' else ''
        p.setdefault('summary',d['summary'] if len(d.get('summary',''))>len(s) else s)
        if d.get('how'): p.setdefault('how',d['how'])
        p.setdefault('date',r['created_at'][:10])
        p.setdefault('tags',tags[:5])
        if not old: p.setdefault('tools',tools(n,r['default_branch']))
        if (r.get('homepage') or '').startswith('https://'): p.setdefault('live',r['homepage'])
        elif r.get('has_pages'): p.setdefault('live',f'https://{ME}.github.io/{n}/')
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
