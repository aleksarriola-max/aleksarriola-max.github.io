// Records a captioned video tour of a live app and saves <slug>.mp4 + <slug>-poster.jpg.
// node .github/portfolio/record_tour.mjs <slug> [...slugs]
import {chromium} from 'playwright-core';
import {readFileSync,writeFileSync,mkdirSync,rmSync,existsSync,statSync,mkdtempSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import http from 'node:http';import path from 'node:path';import os from 'node:os';
const OUT='assets/videos/projects',W=1280,H=720;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const TYPES={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2'};
// "repo:name" tours have no public site: clone the public repo and serve its files here.
async function localSite(repo){
  let dir=process.env.TOUR_REPOS&&path.join(process.env.TOUR_REPOS,repo);
  if(!dir||!existsSync(dir)){dir=path.join(mkdtempSync(path.join(os.tmpdir(),'tour-')),'site');
    execFileSync('git',['clone','-q','--depth','1',`https://github.com/aleksarriola-max/${repo}.git`,dir]);}
  const srv=http.createServer((q,r)=>{let p=path.join(dir,path.normalize(decodeURIComponent(q.url.split('?')[0])));if(!p.startsWith(dir))p=dir;
    if(existsSync(p)&&statSync(p).isDirectory())p=path.join(p,'index.html');if(!existsSync(p)){r.writeHead(404);return r.end();}
    r.writeHead(200,{'content-type':TYPES[path.extname(p)]||'application/octet-stream'});r.end(readFileSync(p));});
  await new Promise(r=>srv.listen(0,r));return {url:`http://localhost:${srv.address().port}/`,close:()=>srv.close()};
}
// A project that already has its own film: "tour":{"film":"path/in/repo.mp4","max":75,"posterAt":6}
function ownFilm(slug,cfg){
  const t=cfg.tour,dir=path.join(mkdtempSync(path.join(os.tmpdir(),'film-')),'r');
  execFileSync('git',['clone','-q','--depth','1',`https://github.com/aleksarriola-max/${cfg.repo}.git`,dir],{env:{...process.env,GIT_TERMINAL_PROMPT:'0'}});
  const src=path.join(dir,path.normalize(t.film)),out=`${OUT}/${slug}.mp4`;if(!src.startsWith(dir)||!existsSync(src))throw new Error('film not found: '+t.film);
  for(const crf of[24,28,32]){execFileSync('ffmpeg',['-y','-loglevel','error','-t',String(t.max||90),'-i',src,'-vf',`scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2,format=yuv420p`,'-c:v','libx264','-preset','medium','-crf',String(crf),'-c:a','aac','-b:a','96k','-movflags','+faststart',out]);if(statSync(out).size<8e6)break;}
  execFileSync('ffmpeg',['-y','-loglevel','error','-ss',String(t.posterAt??2),'-i',out,'-frames:v','1','-q:v','3',`${OUT}/${slug}-poster.jpg`]);
  rmSync(dir,{recursive:true,force:true});return{slug,film:t.film,mb:+(statSync(out).size/1e6).toFixed(2),problems:[]};
}
async function overlay(page,text,cur){
  await page.evaluate(([text,cur])=>{
    let b=document.getElementById('__cap');
    if(!b){b=document.createElement('div');b.id='__cap';b.setAttribute('popover','manual');Object.assign(b.style,{position:'fixed',inset:'auto 0 26px 0',margin:'0 auto',width:'fit-content',maxWidth:'1000px',background:'rgba(13,18,16,.94)',color:'#eef4e7',font:'600 23px/1.35 system-ui,sans-serif',padding:'13px 24px',border:'0',borderRadius:'6px',textAlign:'center',zIndex:2147483647,pointerEvents:'none'});document.documentElement.append(b);
      const c=document.createElement('div');c.id='__cur';c.setAttribute('popover','manual');Object.assign(c.style,{position:'fixed',inset:'auto',margin:0,padding:0,width:'24px',height:'24px',boxSizing:'border-box',borderRadius:'50%',border:'3px solid #fff',background:'rgba(20,30,25,.55)',boxShadow:'0 1px 6px rgba(0,0,0,.6)',zIndex:2147483647,pointerEvents:'none',transition:'left .55s ease,top .55s ease'});document.documentElement.append(c);}
    const c=document.getElementById('__cur');
    for(const el of [b,c]){try{el.hidePopover()}catch{}try{el.showPopover()}catch{}}   // stay above modal dialogs
    b.textContent=text||'';b.style.display=text?'block':'none';
    c.style.left=(cur[0]-12)+'px';c.style.top=(cur[1]-12)+'px';
  },[text,cur]).catch(()=>{});
}
async function find(page,what){
  const css=what.startsWith('css=');
  const opts=css?[page.locator(what.slice(4))]:[page.getByRole('button',{name:what}),page.getByRole('link',{name:what}),page.getByLabel(what),page.getByText(what)];
  const end=Date.now()+8000;
  while(Date.now()<end){for(const o of opts)for(let i=0,n=Math.min(await o.count(),8);i<n;i++)if(await o.nth(i).isVisible())return o.nth(i);await sleep(250);}
  throw new Error('not found: '+what);
}
async function tour(browser,slug){
  const cfg=JSON.parse(readFileSync(`portfolio/projects/${slug}.json`,'utf8'));
  if(cfg.tour?.film)return ownFilm(slug,cfg);
  let url=cfg.tour?.url||cfg.live,site;
  if(url?.startsWith('repo:')){site=await localSite(url.slice(5));url=site.url;}
  if(!url)throw new Error('no live link to record');
  const ctx=await browser.newContext({viewport:{width:W,height:H},locale:cfg.tour?.locale||'en-US',colorScheme:cfg.tour?.colorScheme||'light'});
  const page=await ctx.newPage();const smooth=!!cfg.tour?.smooth;
  if(smooth)await page.clock.install();   // heavy 3D: stop the page's clock and take the film frame by frame
  const log=[];let cur=[W/2,H/2],cap='';
  page.on('dialog',d=>d.dismiss().catch(()=>{}));
  const res=await page.goto(url,{waitUntil:'load',timeout:90000});
  if(res&&res.status()>=400)throw new Error(`${url} answered ${res.status()}`);
  await sleep(cfg.tour?.settle??5000);
  let steps=cfg.tour?.steps;
  if(!steps?.length){   // nobody wrote a tour: show the top, then stop at the page's own headings
    const heads=await page.evaluate(()=>{const o=[];let y=250;for(const h of document.querySelectorAll('h2,h3')){const t=h.innerText.trim().replace(/\s+/g,' '),r=h.getBoundingClientRect(),p=r.top+scrollY;if(r.height&&t.length>2&&t.length<70&&p-y>180){o.push([t,p]);y=p;}}return o.slice(0,4);});
    const line=(cfg.summary||cfg.title).match(/^.*?[.!?](?=\s|$)/)?.[0]||cfg.summary||cfg.title;
    steps=[{say:line.length<95?line:cfg.title,wait:3500,poster:true}];let y=0;
    for(const[t,p]of heads){steps.push({say:t,scroll:Math.round(p-120-y),wait:2300});y=p-120;}
    if(!heads.length)steps.push({scroll:500,wait:1500},{scroll:500,wait:1500});
    steps.push({say:cfg.title,to:'css=body',wait:1500});
  }
  const tmp=mkdtempSync(path.join(os.tmpdir(),'frames-'));const frames=[];
  let posterDone=false,rolling=false,film=0;const FPS=15;
  const cut=async()=>{await page.clock.fastForward(1000/FPS);const n=`${tmp}/${String(frames.length).padStart(5,'0')}.jpg`;await page.screenshot({path:n,type:'jpeg',quality:88,timeout:120000});frames.push([n,film]);film+=1/FPS;};
  const pause=async ms=>{if(!smooth||!rolling)return sleep(ms);for(let i=0;i<Math.max(1,Math.round(ms*FPS/1000));i++)await cut();};
  const show=v=>page.evaluate(v=>['__cap','__cur'].forEach(i=>{const e=document.getElementById(i);if(e)e.style.visibility=v;}),v).catch(()=>{});
  const poster=async()=>{await show('hidden');await page.screenshot({path:`${OUT}/${slug}-poster.jpg`,type:'jpeg',quality:78,timeout:120000});posterDone=true;await show('');};
  const run=async s=>{
    if(s.say!==undefined)cap=s.say;
    if(s.goto){await page.goto(new URL(s.goto,page.url()).href,{waitUntil:'load',timeout:60000});await pause(s.settle??2000);}
    await overlay(page,cap,cur);
    if(s.click||s.type||s.select){
      const el=await find(page,s.click||s.into||s.select);await el.scrollIntoViewIfNeeded().catch(()=>{});
      const b=await el.boundingBox();if(b){cur=[b.x+b.width/2,b.y+b.height/2];await overlay(page,cap,cur);await pause(650);}
      if(s.click)await el.click({timeout:6000}).catch(()=>el.dispatchEvent('click'));
      if(s.type){await el.click({timeout:6000});if(s.replace)await el.fill('');await el.pressSequentially(s.type,{delay:65});}
      if(s.select)await el.selectOption(s.option);
      await pause(s.after??1400);await overlay(page,cap,cur);
    }
    if(s.press){await page.keyboard.press(s.press);await pause(500);}
    if(s.to){const el=await find(page,s.to);await el.evaluate(e=>e.scrollIntoView({behavior:'smooth',block:'start'}));await pause(1500);}
    if(s.scroll){const n=Math.ceil(Math.abs(s.scroll)/(smooth?50:22));await page.mouse.move(cur[0],cur[1]);for(let i=0;i<n;i++){smooth?await page.evaluate(d=>scrollBy({top:d,behavior:'instant'}),s.scroll/n):await page.mouse.wheel(0,s.scroll/n);await pause(28);}await pause(500);}
    if(s.wait)await pause(s.wait);
    if(s.poster){await poster();}
  };
  const attempt=async(s,i,tag)=>{try{await run(s);}catch(e){log.push(`${tag} ${i+1}: ${e.message.split('\n')[0]}`);}};
  for(const[i,s]of(cfg.tour?.setup||[]).entries())await attempt(s,i,'setup');   // before the camera starts
  const t0=Date.now(),late=()=>smooth?film>60:Date.now()-t0>75000;let cdp,on=true;
  if(smooth){rolling=true;await page.clock.pauseAt(await page.evaluate(()=>Date.now())+2000);await page.screenshot({type:'jpeg',timeout:180000});}
  else{cdp=await ctx.newCDPSession(page);
  cdp.on('Page.screencastFrame',f=>{cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});if(!on)return;const n=`${tmp}/${String(frames.length).padStart(5,'0')}.jpg`;writeFileSync(n,Buffer.from(f.data,'base64'));frames.push([n,f.metadata.timestamp]);});
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:88,maxWidth:W,maxHeight:H});}
  for(const[i,s]of steps.entries()){if(late()){log.push('stopped: too long');break;}await attempt(s,i,'step');}
  await overlay(page,cap,cur);await pause(1200);on=false;await cdp?.send('Page.stopScreencast').catch(()=>{});
  if(!posterDone)await poster();
  await ctx.close();site?.close();
  if(frames.length<5)throw new Error('almost nothing was recorded');
  const end=frames.at(-1)[1]+(smooth?1/FPS:.8);
  writeFileSync(`${tmp}/list.txt`,frames.map(([n,t],i)=>`file '${n}'\nduration ${Math.max(.001,(frames[i+1]?.[1]??end)-t).toFixed(4)}`).join('\n')+`\nfile '${frames.at(-1)[0]}'\n`);
  for(const crf of[23,28,32]){
    execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',`${tmp}/list.txt`,'-vf',`fps=30,scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2,format=yuv420p`,'-c:v','libx264','-preset','medium','-crf',String(crf),'-movflags','+faststart',`${OUT}/${slug}.mp4`]);
    if(statSync(`${OUT}/${slug}.mp4`).size<4e6)break;}
  rmSync(tmp,{recursive:true,force:true});
  return{slug,seconds:Math.round(end-frames[0][1]),frames:frames.length,mb:+(statSync(`${OUT}/${slug}.mp4`).size/1e6).toFixed(2),steps:steps.length,problems:log};
}
mkdirSync(OUT,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--hide-scrollbars','--mute-audio',...(process.env.CHROME_ARGS||'').split(' ').filter(Boolean)]});
const report=[];
for(const slug of process.argv.slice(2)){try{const r=await tour(browser,slug);report.push(r);console.log(JSON.stringify(r));}catch(e){report.push({slug,error:e.message.split('\n')[0]});console.log(`::warning::${slug}: ${e.message.split('\n')[0]}`);}}
await browser.close();
writeFileSync('tour-report.json',JSON.stringify(report,null,1));
