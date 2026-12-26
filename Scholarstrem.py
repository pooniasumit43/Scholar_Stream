# ScholarStream - Focus Learning Platform - ONLY STUDY
# Setup:  pip install flask yt-dlp
# Run:    python ScholarStream.py  ->  http://127.0.0.1:5006
from flask import Flask, request, jsonify
import re, subprocess, json, os, sys, time, html, threading

app = Flask(__name__)
BLOCKED = ["comedy", "funny", "music", "song", "arijit", "gaming", "game", "pubg", "free fire",
           "cricket", "movie", "trailer", "vlog", "roast", "meme", "viral", "reels", "dance",
           "bollywood", "netflix", "big boss", "kapil", "prank", "tiktok", "entertainment",
           "celebrity", "gossip"]
BLOCK_RE = re.compile(r"\b(" + "|".join(map(re.escape, BLOCKED)) + r")s?\b", re.I)
CATEGORIES = {
    "maths": "maths full lesson tricks", "science": "science class lecture",
    "english": "english grammar class", "ssc": "SSC CHSL GD exam preparation class",
    "upsc": "UPSC preparation lecture", "railway": "railway RRB exam preparation class",
    "reasoning": "reasoning tricks class", "computer": "computer basics class for exams",
}
_cache = {}


def is_blocked(text):
    return bool(BLOCK_RE.search(text or ""))


def fmt_dur(sec):
    if not sec:
        return ""
    h, rest = divmod(int(sec), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def search_videos(query, page):
    n = 36 * ((page - 1) // 3 + 1)  # ek search me 3 page
    key = (query.lower(), n)
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < 21600:
        items = hit[1]
    else:
        out = subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--no-warnings", "-J", "--flat-playlist", f"ytsearch{n}:{query}"],
            capture_output=True, text=True, encoding="utf-8", timeout=80,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if out.returncode != 0:
            raise RuntimeError(out.stderr[-300:])
        items = []
        for e in json.loads(out.stdout).get("entries", []):
            if not e or not e.get("id"):
                continue
            title, ch = e.get("title") or "", e.get("channel") or e.get("uploader") or ""
            if not is_blocked(title) and not is_blocked(ch):
                items.append({"id": e["id"], "title": title, "channel": ch, "duration": fmt_dur(e.get("duration"))})
        if len(_cache) >= 200:
            _cache.pop(list(_cache)[0], None)
        _cache[key] = (time.time(), items)
    return items[(page - 1) * 12: page * 12]


HTML = r"""<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ScholarStream - Focus Learning Platform</title>
<style>
:root{--ink:#0b1220;--card:#152036;--line:#26344f;--green:#34d399;--amber:#fbbf24;--soft:#9fb0cc}
*{box-sizing:border-box;margin:0;font-family:Inter,system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
body{color:#eef4ff;background:var(--ink);min-height:100vh;padding-bottom:calc(84px + env(safe-area-inset-bottom));overflow-x:hidden}
header{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:12px 14px;background:#0b1220ee;border-bottom:1px solid var(--line)}
header b{font-size:21px;cursor:pointer}b span{color:var(--green)}
header form{display:flex;flex:1 1 220px;background:#fff;border-radius:50px;padding:4px}
header input{flex:1;min-width:0;border:0;outline:0;background:none;padding:6px 12px;color:#111;font-size:16px}
main{max-width:1150px;margin:auto;padding:14px}
input,textarea{border:1px solid var(--line);border-radius:14px;padding:11px;background:#fff;color:#111;font-size:16px}
button{min-height:40px;border:1px solid var(--line);border-radius:50px;padding:8px 16px;background:#1d2a45;color:#eef4ff;cursor:pointer;font-weight:700;transition:transform .15s,background .2s}
button:hover{transform:translateY(-2px)}button:active{transform:scale(.95)}
button:focus-visible{outline:2px solid var(--amber)}
button.on,.go{background:var(--green);border-color:var(--green);color:#052e1c}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:12px}
.box{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:18px;margin-bottom:14px}
.hero{background:linear-gradient(120deg,#059669,#1e3a8a,#065f46);background-size:220% 220%;animation:flow 9s ease infinite}
.hero h1{font-size:clamp(28px,8vw,44px);line-height:1.1;margin-top:6px}
.cols{display:grid;grid-template-columns:2fr 1fr;gap:14px}
.focus{text-align:center}
#ring{--p:100;width:180px;aspect-ratio:1;margin:14px auto;border-radius:50%;display:grid;place-items:center;background:radial-gradient(var(--card) 63%,#0000 64%),conic-gradient(var(--amber) calc(var(--p)*1%),var(--line) 0)}
#timer{font-size:40px;font-weight:900;font-variant-numeric:tabular-nums}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.four{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.four button{padding:8px 0}
#mins{width:84px;text-align:center}
#count{margin:10px 0;font-size:20px}
progress{width:100%;height:12px;border:0;border-radius:9px;overflow:hidden;background:var(--line);appearance:none}
progress::-webkit-progress-bar{background:var(--line)}progress::-webkit-progress-value{background:var(--green);transition:width .5s}
#chips{display:flex;gap:8px;overflow-x:auto;padding:6px 0 10px;scrollbar-width:none}#chips button{white-space:nowrap;flex:none}
#title,#libTitle,#now{margin:10px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;cursor:pointer;transition:transform .2s,border-color .2s;animation:up .4s backwards}
.card:hover{transform:translateY(-4px);border-color:var(--green)}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}
.card h4{margin:10px 12px 6px;font-size:14px;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card p{margin:0 12px 12px;font-size:12px;color:var(--soft)}
.bar{height:4px;background:var(--amber)}
#msg{color:var(--soft);text-align:center;margin:12px}#more{margin:auto}
#yt{width:100%;aspect-ratio:16/9;border:0;display:block;border-radius:16px}
#notes{width:100%;min-height:180px;resize:vertical}#noteTitle{width:100%;margin:10px 0}
#player.focus{position:fixed;inset:0;z-index:20;overflow:auto;background:#000;padding:12px;text-align:left}
nav{position:fixed;bottom:0;left:0;right:0;z-index:10;display:grid;grid-template-columns:repeat(5,1fr);padding:6px 6px calc(6px + env(safe-area-inset-bottom));background:#111b2e;border-top:1px solid var(--line)}
nav button{min-width:0;padding:4px 0;border:0;background:none;color:var(--soft);font-size:11px;border-radius:14px}
nav button i{display:block;font-style:normal;font-size:19px}
nav button.on{background:#34d39922;color:var(--green)}
#toast{position:fixed;bottom:90px;left:50%;transform:translateX(-50%);background:#fff;color:#111;padding:10px 18px;border-radius:50px;font-weight:700;z-index:30;width:max-content;max-width:90vw}
[hidden]{display:none!important}
@keyframes up{from{opacity:0;transform:translateY(14px)}}
@keyframes flow{50%{background-position:100% 50%}}
@media(max-width:700px){.cols{grid-template-columns:minmax(0,1fr);gap:0}.grid{grid-template-columns:minmax(0,1fr)}header form{flex-basis:100%}main{padding:12px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body>
<header><b onclick="location.href='/'">🎓 Scholar<span>Stream</span></b>
<form id="search"><input id="q" placeholder="Kya padhna hai?" value="__Q__"><button class="go">Search</button></form></header>
<main>
<section id="player" hidden><div class="cols"><div><div id="ytbox"><div id="yt"></div></div>
<h3 id="now"></h3><div class="row">Speed: <button data-speed="0.5">0.5x</button><button class="on" data-speed="1">1x</button><button data-speed="1.5">1.5x</button><button data-speed="2">2x</button>
<button id="bookmark">Bookmark</button><button id="focus">Focus Mode</button></div></div>
<div class="box"><b>Notes</b><br><input id="noteTitle" placeholder="Note title"><textarea id="notes" placeholder="Formula, trick, important point..."></textarea>
<div class="row"><button class="go" id="save">Save Notes</button><button id="clear">Clear</button><button id="down">Download</button></div></div></div></section>

<section id="home">
<div class="box hero"><small>Study only. No distraction.</small><h1>Learn. Focus. Achieve.</h1></div>
<div class="cols"><div class="box focus"><b>Focus Timer</b><div id="ring"><div id="timer">25:00</div></div>
<div class="four"><button data-min="10">10m</button><button data-min="25">25m</button><button data-min="45">45m</button><button data-min="60">60m</button></div>
<div class="row" style="justify-content:center"><input id="mins" type="number" min="1" max="180" value="25"> minute</div>
<div class="three"><button class="go" id="start">Start</button><button id="pause">Pause</button><button id="reset">Reset</button></div></div>
<div class="box"><b>Today's Progress</b><h3 id="count"></h3><progress id="goal" value="0"></progress>
<div class="row"><button class="go" id="done">Mark Video Done</button><button id="setGoal">Set Goal</button></div></div></div>
<div id="chips"></div><h3 id="title"></h3><div id="grid" class="grid"></div>
<p id="msg"></p><div class="row"><button class="go" id="more">Load More</button></div>
</section>

<section id="lib" hidden><h3 id="libTitle"></h3><div class="row"><input id="find" placeholder="Search notes..."><button id="export">Export All Notes</button><button id="wipe">Clear History</button></div><div id="list" class="grid"></div></section>
</main>
<nav><button data-nav="home" class="on"><i>🏠</i>Home</button><button data-nav="history"><i>🕘</i>History</button><button data-nav="notes"><i>📝</i>Notes</button><button data-nav="playlist"><i>🔖</i>Playlist</button><button data-nav="continue"><i>▶️</i>Continue</button></nav>
<div id="toast" hidden></div>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const ls=(k,d)=>{try{return JSON.parse(localStorage.getItem('scholar_'+k))??d}catch(e){return d}};
const save=(k,v)=>{try{localStorage.setItem('scholar_'+k,JSON.stringify(v))}catch(e){toast('Storage full hai')}};
const blockRe=new RegExp('\\b('+__BLOCKED_JSON__.join('|')+')s?\\b','i');
const names={maths:'Maths',science:'Science',english:'English',ssc:'SSC CHSL / GD',upsc:'UPSC',railway:'Railway',reasoning:'Reasoning',computer:'Computer'};
let id="__VIDEO_ID__",title='',cat='maths',query='',page=1,req=0,busy=false,player=null,ready=false,speed=1;
function toast(t){$('toast').textContent=t;$('toast').hidden=false;clearTimeout(toast.t);toast.t=setTimeout(()=>$('toast').hidden=true,2500)}

/* timer + progress */
let tick=null,left=1500,total=1500;
const fmt=s=>Math.floor(s/60)+':'+String(s%60).padStart(2,'0');
const mins=()=>Math.min(180,Math.max(1,parseInt($('mins').value)||25));
function draw(){$('timer').textContent=fmt(left);$('ring').style.setProperty('--p',left/total*100)}
function stop(){clearInterval(tick);tick=null}
function reset(){stop();left=total=mins()*60;draw()}
$('mins').onchange=reset;
document.querySelectorAll('[data-min]').forEach(b=>b.onclick=()=>{$('mins').value=b.dataset.min;reset()});$('reset').onclick=reset;$('pause').onclick=stop;
$('start').onclick=()=>{
  if(tick) return; if(!left) reset();
  const end=Date.now()+left*1000;
  tick=setInterval(()=>{
    left=Math.max(0,Math.round((end-Date.now())/1000));draw();
    if(!left){stop();const s=stats();s.min+=total/60;save('stats',s);progress();toast('Focus session complete! Break lo')}
  },500);
};
const today=()=>new Date().toLocaleDateString('en-CA');
function stats(){const s=ls('stats',{});return s.day===today()?s:{day:today(),done:0,min:0}}
function progress(){const s=stats(),g=+ls('goal',5)||5;$('count').textContent=s.done+' / '+g+' videos, '+s.min+' min';$('goal').max=g;$('goal').value=s.done}
$('done').onclick=()=>{const s=stats();s.done++;save('stats',s);progress()};
$('setGoal').onclick=()=>{const g=parseInt(prompt('Aaj kitne videos?','5'));if(g>0){save('goal',g);progress()}};

/* player */
const yt=new Promise(res=>{window.onYouTubeIframeAPIReady=res;const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';document.head.appendChild(s)});
function remember(){
  if(!title) return;
  save('history',[{id,title},...ls('history',[]).filter(v=>v.id!==id)].slice(0,60));
}
function onState(e){
  const d=player.getVideoData();
  if(blockRe.test(d.title||'')){player.stopVideo();$('player').hidden=true;return toast('Blocked: study only')}
  if(e.data===1){player.setPlaybackRate(speed);if(!title&&d.title){title=d.title;$('now').textContent=title;remember()}}
  if(e.data===0){const p=ls('pos',{});delete p[id];save('pos',p);player.cueVideoById(id)}
}
async function openVideo(v,t){
  if(blockRe.test(t)) return toast('Blocked: study only');
  show('home');id=v;title=t;$('player').hidden=false;$('now').textContent=t||'Loading...';
  remember();
  const n=ls('notes',[]).find(x=>x.id===v);$('notes').value=n?n.text:'';$('noteTitle').value=n?n.title:'';
  scrollTo({top:0,behavior:'smooth'});
  await yt;
  if(v!==id) return;
  const start=Math.floor(ls('pos',{})[v]?.t||0);
  if(ready) player.loadVideoById(v,start);
  else if(!player) player=new YT.Player('yt',{videoId:v,playerVars:{autoplay:1,playsinline:1,rel:0,start},events:{
    onReady:()=>{ready=true;if(player.getVideoData().video_id!==id) player.loadVideoById(id)},
    onStateChange:onState,onError:()=>toast('Ye video play nahi ho sakta')}});
}
setInterval(()=>{
  if(!ready||player.getPlayerState()!==1) return;
  const p=ls('pos',{});p[id]={t:player.getCurrentTime(),d:player.getDuration()};save('pos',p);
},3000);
$('focus').onclick=()=>{const on=$('player').classList.toggle('focus');document.body.style.overflow=on?'hidden':'';$('focus').textContent=on?'Exit Focus':'Focus Mode'};
$('bookmark').onclick=()=>{const l=ls('playlist',[]);if(!l.some(v=>v.id===id)) save('playlist',[{id,title:title||'Video'},...l]);toast('Playlist me hai')};

/* notes */
function download(name,text){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/plain'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
$('save').onclick=()=>{
  const note={id,title:$('noteTitle').value.trim()||title||'Untitled',text:$('notes').value,at:new Date().toLocaleString()};
  save('notes',[note,...ls('notes',[]).filter(n=>n.id!==id)]);toast('Notes saved');
};
$('clear').onclick=()=>{$('notes').value=$('noteTitle').value=''};
$('down').onclick=()=>$('notes').value?download('ScholarStream-Notes.txt',$('notes').value):toast('Notes khali hain');
$('export').onclick=()=>{const l=ls('notes',[]);if(!l.length) return toast('Koi note nahi');download('All-Notes-ScholarStream.txt',l.map(n=>n.title+'\n'+n.at+'\n'+n.text).join('\n\n---\n\n'))};

/* lists */
function card(v){
  const p=ls('pos',{})[v.id];
  return `<div class="card" data-id="${esc(v.id)}" data-title="${esc(v.title)}"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/${esc(v.id)}/mqdefault.jpg">`
   +(p&&p.d?`<div class="bar" style="width:${Math.min(100,p.t/p.d*100)}%"></div>`:'')
   +`<h4>${esc(v.title)}</h4><p>${esc(v.channel||'')} ${esc(v.duration||'')}</p></div>`;
}
let view='home';
function show(name){
  view=name;$('home').hidden=name!=='home';$('lib').hidden=name==='home';
  if(name!=='home'){$('player').hidden=true;if(ready) player.pauseVideo()}
  document.querySelectorAll('[data-nav]').forEach(b=>b.classList.toggle('on',b.dataset.nav===name));
  if(name!=='home') render();
}
function render(){
  $('libTitle').textContent={history:'History',notes:'My Notes',playlist:'My Playlist',continue:'Continue Watching'}[view];
  $('find').hidden=$('export').hidden=view!=='notes';$('wipe').hidden=view!=='history';
  let out;
  if(view==='notes'){
    const f=$('find').value.toLowerCase();
    out=ls('notes',[]).filter(n=>(n.title+n.text).toLowerCase().includes(f)).map(n=>`<div class="box"><b>${esc(n.title)}</b><br><small>${esc(n.at)}</small><p style="white-space:pre-wrap">${esc(n.text.slice(0,300))}</p><button class="go" data-open="${esc(n.id)}">Open Video</button> <button data-del="${esc(n.id)}">Delete</button></div>`).join('');
  }else if(view==='continue'){
    const p=ls('pos',{});out=ls('history',[]).filter(v=>p[v.id]&&p[v.id].t>5&&p[v.id].t<p[v.id].d-10).map(card).join('');
  }else out=ls(view,[]).map(card).join('');
  $('list').innerHTML=out||'<p>Abhi kuch nahi hai.</p>';
}
$('find').oninput=render;
$('wipe').onclick=()=>{save('history',[]);render()};

/* search */
async function load(append){
  const my=++req;busy=true;if(!append) $('grid').innerHTML='';
  $('msg').textContent='Loading study videos...';
  try{
    const r=await fetch('/api/search?page='+page+'&cat='+cat+'&q='+encodeURIComponent(query)),d=await r.json();
    if(my!==req) return;
    if(!r.ok) throw new Error(d.error);
    $('grid').insertAdjacentHTML('beforeend',d.videos.map(card).join(''));
    $('msg').textContent=d.videos.length?'':'Aur videos nahi mile.';
  }catch(e){if(my===req){$('msg').textContent=e.message;if(append) page--}}
  finally{if(my===req) busy=false}
}
function browse(c,q){
  if(blockRe.test(q)) return toast('This topic is blocked. Only study allowed.');
  cat=c;query=q;page=1;show('home');
  $('title').textContent=q?'Results for "'+q+'"':names[c]+' - Study Videos';
  document.querySelectorAll('[data-cat]').forEach(b=>b.classList.toggle('on',!q&&b.dataset.cat===c));
  load(false);
}
$('chips').innerHTML=Object.entries(names).map(([k,v])=>`<button data-cat="${k}">${v}</button>`).join('');
$('search').onsubmit=e=>{e.preventDefault();const q=$('q').value.trim();if(q) browse(cat,q)};
$('more').onclick=()=>{if(!busy&&page<10){page++;load(true)}};
document.onclick=e=>{
  const t=e.target.closest('[data-id],[data-cat],[data-nav],[data-open],[data-del],[data-speed]');if(!t) return;
  const d=t.dataset;
  if(d.id) openVideo(d.id,d.title);
  if(d.cat){$('q').value='';browse(d.cat,'')}
  if(d.nav) show(d.nav);
  if(d.open) openVideo(d.open,(ls('history',[]).find(v=>v.id===d.open)||{}).title||'');
  if(d.del){save('notes',ls('notes',[]).filter(n=>n.id!==d.del));render()}
  if(d.speed){speed=+d.speed;if(ready) player.setPlaybackRate(speed);document.querySelectorAll('[data-speed]').forEach(b=>b.classList.toggle('on',b===t))}
};
progress();
const first=id;
browse('maths',$('q').value.trim());
if(first) openVideo(first,'');
</script></body></html>
"""


@app.route("/")
def index():
    q = html.escape(request.args.get("q", "")[:100], quote=True).replace("__", "")
    vid = request.args.get("v", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", vid):
        vid = ""
    return (HTML.replace("__VIDEO_ID__", vid).replace("__BLOCKED_JSON__", json.dumps(BLOCKED))
            .replace("__Q__", q))


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()[:100]
    try:
        page = max(1, min(10, int(request.args.get("page", 1))))
    except ValueError:
        page = 1
    if q and is_blocked(q):
        return jsonify(error="Only study content is allowed."), 403
    query = q + " study lecture" if q else CATEGORIES.get(request.args.get("cat", "maths"))
    if not query:
        return jsonify(error="Unknown category"), 400
    try:
        return jsonify(videos=search_videos(query, page))
    except Exception as e:
        app.logger.error("Search failed: %s", e)
        return jsonify(error="Search nahi ho payi. yt-dlp install/update karke dobara try karo."), 500


def warm_cache():
    for query in CATEGORIES.values():
        try:
            search_videos(query, 1)
        except Exception as e:
            app.logger.warning("Warm cache failed: %s", e)


threading.Thread(target=warm_cache, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5006)), debug=False)
