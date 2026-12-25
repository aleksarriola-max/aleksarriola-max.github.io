#!/usr/bin/env python3
"""Turn portfolio/projects/*.json into project pages, the site's data file and the llms.txt list.
A project is only published once its video tour and poster exist."""
import glob, html, json, os, re, sys
E=lambda s: html.escape(str(s), quote=True)
VID='assets/videos/projects'; SITE='https://aleksarriola-max.github.io'
CATS={'AI & Agents','Finance','Blockchain','Live Apps','Award Winners'}

def links(p):
    l=[{'label':'Launch live app ↗','href':p['live']}] if p.get('live') else []
    l+=p.get('links',[])
    if p.get('repo') and not p.get('private'): l.append({'label':'Code ↗','href':'https://github.com/aleksarriola-max/'+p['repo']})
    return l

def load():
    out=[]
    for f in glob.glob('portfolio/projects/*.json'):
        p=json.load(open(f,encoding='utf-8'))
        miss=[k for k in ('slug','title','kicker','summary','date') if not p.get(k)]
        if miss: sys.exit(f'{f}: missing {", ".join(miss)}')
        if not re.fullmatch(r'[a-z0-9-]+',p['slug']) or p['slug']!=os.path.basename(f)[:-5]: sys.exit(f'{f}: slug must match the file name')
        if any(not l['href'].startswith('https://') for l in links(p)): sys.exit(f'{f}: links must start with https://')
        out.append(p)
    return sorted(out,key=lambda p:(p['date'],p['slug']),reverse=True)

def page(p):
    s=p['slug']; tags=''.join(f'<li>{E(t)}</li>' for t in p.get('tags',[]))
    acts=''.join(f'<a class="action" href="{E(l["href"])}">{E(l["label"])}</a>' for l in links(p))
    how=''.join(f'<li>{E(x)}</li>' for x in p.get('how',[]))
    how=f'''
    <section aria-labelledby="walkthrough">
      <h2 id="walkthrough">How it works</h2>
      <ol>{how}</ol>
    </section>''' if how else ''
    note=f'''
    <section aria-labelledby="limits">
      <h2 id="limits">Good to know</h2>
      <p>{E(p["note"])}</p>
    </section>''' if p.get('note') else ''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{E(p['summary'])}">
  <meta property="og:title" content="{E(p['title'])} | Aleks Arriola">
  <meta property="og:description" content="{E(p['summary'])}">
  <meta property="og:image" content="{SITE}/{VID}/{s}-poster.jpg">
  <title>{E(p['title'])} | Aleks Arriola</title>
  <link rel="stylesheet" href="/projects/project.css">
</head>
<body>
  <main>
    <nav aria-label="Portfolio"><a href="/#coding">← Coding Projects</a></nav>
    <header>
      <p class="kicker">{E(p['kicker'])}</p>
      <h1>{E(p['title'])}</h1>
      <p class="intro">{E(p['summary'])}</p>
      <ul class="tags" aria-label="Technologies and topics">{tags}</ul>
      <div class="actions">{acts}</div>
    </header>
    <section id="tour" aria-labelledby="tour-heading">
      <h2 id="tour-heading">Video tour</h2>
      <video controls playsinline preload="metadata" poster="/{VID}/{s}-poster.jpg" aria-label="{E(p['title'])} video tour"><source src="/{VID}/{s}.mp4" type="video/mp4"></video>
      <p><a href="/{VID}/{s}.mp4">Open the MP4 directly</a></p>
    </section>{how}{note}
  </main>
  <script src="/assets/js/project-box.js" defer></script>
</body>
</html>
'''

def main():
    ready=[];waiting=[]
    for p in load():
        ok=all(os.path.exists(f'{VID}/{p["slug"]}{x}') for x in ('.mp4','-poster.jpg'))
        (ready if ok else waiting).append(p)
    rows=[];es={}
    for p in ready:
        s=p['slug'];os.makedirs(f'projects/{s}',exist_ok=True)
        open(f'projects/{s}/index.html','w',encoding='utf-8').write(page(p))
        cats=[c for c in p.get('cats',[]) if c in CATS]
        if p.get('live') and 'Live Apps' not in cats: cats.append('Live Apps')
        rows.append({'title':p['title'],'slug':s,'video':f'{VID}/{s}.mp4','poster':f'{VID}/{s}-poster.jpg','kicker':p['kicker'],'cats':cats,'t':p['summary'],'tags':p.get('tags',[]),'links':links(p)})
        for a in ('summary','kicker'):
            if p.get(a+'_es'): es[p[a]]=p[a+'_es']
    js=('/* Generated from portfolio/projects/*.json by .github/portfolio/build.py. Edit those files instead. */\n'
        'window.PROJECT_TOOLS = '+json.dumps({p['slug']:p['tools'] for p in ready if p.get('tools')},ensure_ascii=False)+';\n'
        'window.PROJECTS_ES = '+json.dumps(es,ensure_ascii=False,indent=1)+';\n'
        '(function (list) {\n  var P = window.PORTFOLIO; if (!P || !P.coding) return;\n'
        '  var have = {}; P.coding.forEach(function (c) { have[c.slug] = 1; });\n'
        '  P.coding.unshift.apply(P.coding, list.filter(function (c) { return !have[c.slug]; }));\n'
        '  P.liveApps = P.coding.filter(function (c) { return (c.cats || []).indexOf("Live Apps") >= 0; }).length;\n'
        '})('+json.dumps(rows,ensure_ascii=False,indent=1)+');\n')
    open('assets/js/projects-auto.js','w',encoding='utf-8').write(js)
    a,b='<!-- projects:auto -->','<!-- /projects:auto -->'
    t=open('llms.txt',encoding='utf-8').read()
    block=a+'\n## Recent projects\n'+''.join(f"- {p['title']}: {p['summary']} {SITE}/projects/{p['slug']}/\n" for p in ready)+b
    t=re.sub(re.escape(a)+'.*?'+re.escape(b),lambda m:block,t,flags=re.S) if a in t else t.rstrip()+'\n\n'+block+'\n'
    open('llms.txt','w',encoding='utf-8').write(t)
    tag='<script src="/assets/js/project-box.js" defer></script>'   # older, hand-written project pages get their box too
    for f in glob.glob('projects/*/index.html'):
        t=open(f,encoding='utf-8').read()
        if tag not in t: open(f,'w',encoding='utf-8').write(t.replace('</body>','  '+tag+'\n</body>'))
    print(f'published {len(ready)}: '+', '.join(p['slug'] for p in ready))
    if waiting: print('::warning::waiting for a tour: '+', '.join(p['slug'] for p in waiting))
if __name__=='__main__': main()
