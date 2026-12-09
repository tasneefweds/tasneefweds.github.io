"""Builds both invitation sites into /home/claude/site.

  /index.html            wedding-only (all guests)
  /<FULL_SLUG>/index.html wedding + reception (reception guests only)

Edit the CONFIG block or the page text below, then run from the repo root: python3 _build/build.py
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene import scene

# ---------------- CONFIG ----------------
BASE_URL = os.environ.get("BASE_URL", "https://tasneefweds.github.io/")  # final site address, with trailing slash
FULL_SLUG = "rk7q2t"            # unguessable folder for the wedding + reception version
SHEET_URL = os.environ.get("SHEET_URL", "https://script.google.com/macros/s/AKfycbzI7VhX-sNf3m4oQfaoqInTaGUQIgPGr1WUVPU79_NBm-otnQNqH0b_WD8klPReIea2Ag/exec")  # Apps Script web-app URL (…/exec); empty = WhatsApp fallback only
CONTACT_NAME = "Towsif If Nur Sayed"
CONTACT_TEL = "+8801330369115"
CONTACT_SHOW = "+880 1330 369115"
GROOM = "Tasneef If Noor Sayed"
BRIDE = "Radhia Ibrahim"
OUT = os.environ.get("OUT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
# ----------------------------------------

EVENTS = {
    "wed": dict(name="Wedding", day="22", wd="Tuesday", iso="2026-12-22T19:30:00+06:00",
                g="20261222T133000Z/20261222T170000Z", host="Hosted by the bride’s family",
                venue="City Hall Convention Center", addr="Agrabad Access Road, Chattogram",
                map="https://share.google/rOHKFy4sctIEGJfi3", colour="#b5302a"),
    "rec": dict(name="Reception", day="23", wd="Wednesday", iso="2026-12-23T19:30:00+06:00",
                g="20261223T133000Z/20261223T170000Z", host="Hosted by the groom’s family",
                venue="Bonanza Port Restaurant", addr="Port Building (Bandar Bhaban), Port Colony Road, Chattogram",
                map="https://maps.app.goo.gl/E3vREJkMsTi5Haz57", colour="#9a6409"),
}
e = html.escape


def gcal(ev):
    from urllib.parse import quote
    return ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + quote(f"{ev['name']}: Tasneef & Radhia")
            + "&dates=" + ev["g"] + "&location=" + quote(ev["venue"] + ", " + ev["addr"])
            + "&details=" + quote(f"Contact: {CONTACT_NAME}, {CONTACT_SHOW}"))


def event_card(k):
    ev = EVENTS[k]
    return f"""
<article class="ev">
  <div class="ev-top" style="background:{ev['colour']}"><div class="day">{ev['day']}</div><div><h3>{ev['name']}</h3><small>{ev['wd']}, December 2026</small></div></div>
  <div class="ev-body">
    <p><span class="lbl">Time</span> 7:30 pm</p>
    <p><span class="lbl">Venue</span> <b>{e(ev['venue'])}</b><br>{e(ev['addr'])}</p>
    <p class="host">{ev['host']}</p>
    <div class="acts"><a class="btn" href="{ev['map']}" target="_blank" rel="noopener">Open in Maps</a><a class="btn" href="{e(gcal(ev))}" target="_blank" rel="noopener">Add to calendar</a></div>
  </div>
</article>"""


ORN = ('<svg class="orn" viewBox="0 0 220 28" aria-hidden="true">'
       '<path class="ln" pathLength="1" d="M92 14H12"/><path class="ln" pathLength="1" d="M128 14H208"/>'
       '<circle class="bd b1" cx="98" cy="14" r="3.4" fill="#f7c531"/><circle class="bd b3" cx="122" cy="14" r="3.4" fill="#f7c531"/>'
       '<circle class="bd b2" cx="110" cy="14" r="5.2" fill="#f08a1c"/>'
       '<path class="bd b3" d="M107 21l3 6 3-6z" fill="#3f8a4a"/>'
       '<circle class="bd b1" cx="12" cy="14" r="1.8" fill="#e3a72f"/><circle class="bd b1" cx="208" cy="14" r="1.8" fill="#e3a72f"/></svg>')

ORN_L = ORN.replace('class="orn"', 'class="orn orn-l"')


def page(variant):
    full = variant == "full"
    keys = ["wed", "rec"] if full else ["wed"]
    pre = "../" if full else ""
    url = BASE_URL + (FULL_SLUG + "/" if full else "")
    thumb = BASE_URL + ("assets/preview-full.jpg" if full else "assets/preview-wedding.jpg")
    if full:
        dates = "Wedding · <b>Tuesday 22 December</b><br>Reception · <b>Wednesday 23 December</b><br>2026 · Chattogram"
        ogdesc = "Wedding on 22 December and reception on 23 December 2026, Chattogram. Tap for details and RSVP."
        invite_line = "at the wedding and wedding reception of their son"
    else:
        dates = "Wedding · <b>Tuesday 22 December 2026</b><br>7:30 pm · Chattogram"
        ogdesc = "Wedding on Tuesday 22 December 2026, 7:30 pm, Chattogram. Tap for details and RSVP."
        invite_line = "at the wedding of their son"
    events_html = "".join(event_card(k) for k in keys)
    grid_cls = "ev-grid two" if full else "ev-grid one"
    # Reception-only JS: left out entirely on the wedding-only page (CLAUDE.md rule 1).
    # Code.gs records reception as 0 for any wedding-only submission, so no field is needed there.
    js_rec_field = "    reception:(yes&&$('cRec').checked)?$('nRec').value:'0',\n" if full else ""
    js_rec_wa = "t+='\\nReception (23 Dec): '+d.reception;" if full else ""
    js_rec_check = "&&d.reception==='0'" if full else ""
    js_events = json.dumps([{"k": k, "name": EVENTS[k]["name"], "iso": EVENTS[k]["iso"]} for k in keys])
    rec_pick = """
        <label class="chk"><input type="checkbox" id="cRec" name="rec"> Reception · 23 Dec</label>
        <select id="nRec" aria-label="Guests for the reception"></select>""" if full else ""
    wa_noscript = "https://wa.me/" + CONTACT_TEL.lstrip("+")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>(function(){{var d=document.documentElement;try{{if('IntersectionObserver' in window&&!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)){{d.className+=' rv';setTimeout(function(){{if(!window.__rv)d.className=d.className.replace(' rv','');}},2500);}}}}catch(e){{}}}})();</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{'Tasneef &amp; Radhia' if full else 'Tasneef &amp; Radhia · Wedding'}</title>
<meta name="description" content="{e(ogdesc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="Tasneef &amp; Radhia">
<meta property="og:description" content="{e(ogdesc)}">
<meta property="og:image" content="{thumb}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0d4650">
<link rel="preload" href="{pre}assets/fonts/lora-600-italic.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{{font-family:Lora;font-weight:400;font-style:normal;src:url({pre}assets/fonts/lora-400-normal.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:Lora;font-weight:500;font-style:normal;src:url({pre}assets/fonts/lora-500-normal.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:Lora;font-weight:500;font-style:italic;src:url({pre}assets/fonts/lora-500-italic.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:Lora;font-weight:600;font-style:italic;src:url({pre}assets/fonts/lora-600-italic.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:AmiriB;src:url({pre}assets/fonts/amiri-bismillah.woff2) format("woff2");font-display:swap}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:#fbfaf7;color:#14262a;font:20px/1.65 Lora,Georgia,serif;overflow-x:hidden}}
h1,h2,h3{{font-family:Lora,Georgia,serif;font-style:italic;font-weight:600;line-height:1.15;margin:0}}
h2{{font-size:36px;color:#0d4650}}
.band{{padding:60px 22px}}
.wrap{{max-width:1000px;margin:0 auto}}
.btn{{display:inline-block;min-height:48px;padding:12px 20px;border-radius:999px;font:500 19px Lora,Georgia,serif;text-decoration:none;border:2px solid #0d4650;color:#0d4650;background:#fff;cursor:pointer;text-align:center;line-height:1.3}}
.btn:focus,input:focus,select:focus,textarea:focus{{outline:3px solid #e3a72f;outline-offset:2px}}
.hero{{position:relative;overflow:hidden;background:#0d4650;background:radial-gradient(120% 80% at 50% 0%,#145a66 0%,#0d4650 45%,#0a3940 100%);color:#f4f1ea;text-align:center;padding:36px 18px 56px}}
.bism{{font-family:AmiriB,"Traditional Arabic","Arabic Typesetting",serif;font-size:34px;line-height:1.4;color:#e3a72f}}
.bism-en{{font-size:17px;opacity:.9;margin:2px 0 18px}}
.arch{{width:300px;max-width:76%;height:auto;display:block;margin:0 auto}}
.moon{{animation:rise 2.4s ease-out both}}
@keyframes rise{{from{{transform:translateY(40px);opacity:0}}to{{transform:none;opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.moon{{animation:none}}}}
.names{{font-size:46px;line-height:1.12;margin-top:24px}}
.amp{{display:block;font-size:32px;color:#e3a72f;margin:6px 0}}
.dates{{margin:18px 0 0;font-size:20px;line-height:1.6}}
.dates b{{font-weight:500;color:#f2b843}}
.inv{{text-align:center}}
.inv p{{max-width:640px;margin:0 auto 6px;font-size:21px;color:#3f5357}}
.who{{font-family:Lora,Georgia,serif;font-style:italic;font-weight:600;color:#14262a!important;font-size:27px!important;line-height:1.3}}
.couple{{font-family:Lora,Georgia,serif;font-style:italic;font-weight:600;color:#0d4650!important;font-size:36px!important;line-height:1.2;margin:4px auto 4px!important}}
.sep{{width:56px;height:1px;background:#e3a72f;margin:22px auto;border:0}}
.cd{{background:#0d4650;color:#f4f1ea;text-align:center}}
.cd-label{{font-size:21px;margin:0 0 16px}}
.cd-row{{display:flex;justify-content:center;flex-wrap:wrap}}
.cd-row div{{min-width:62px;margin:0 6px}}
.cd-row b{{display:block;font:500 46px/1 Lora,Georgia,serif}}
.cd-row span{{font-size:16px;opacity:.85}}
.ev-grid{{display:flex;flex-wrap:wrap;justify-content:center;margin:24px -12px 0}}
.ev{{background:#fff;border:1px solid #dfe4e2;border-radius:18px;overflow:hidden;margin:12px;flex:1 1 380px;max-width:480px}}
.ev-top{{padding:20px 22px;color:#fff;display:flex;align-items:center}}
.ev-top .day{{font:italic 600 62px/1 Lora,Georgia,serif;margin-right:18px}}
.ev-top h3{{font-size:34px}}
.ev-top small{{display:block;font-size:18px;margin-top:4px}}
.ev-body{{padding:20px 22px 24px}}
.ev-body p{{margin:0 0 12px}}
.lbl{{display:block;color:#4d6064;font-size:17px;margin-bottom:2px}}
.ev-body b{{font-weight:500;font-size:21px}}
.host{{font-size:17px;color:#4d6064}}
.acts .btn{{margin:6px 8px 0 0}}
.note{{background:#eef4f3}}
.note .wrap{{max-width:680px}}
.note p{{font-size:21px;margin:0 0 16px}}
.sig{{font-family:Lora,Georgia,serif;font-style:italic;font-weight:600;font-size:26px;margin-top:22px}}
.sig span{{display:block;font-family:Lora,Georgia,serif;font-style:normal;font-weight:400;font-size:18px;color:#4d6064}}
.rsvp .wrap{{max-width:640px}}
.field{{display:block;margin:0 0 20px;font-weight:500;font-size:19px}}
.field input,.field textarea,select{{display:block;width:100%;margin-top:6px;font:20px Lora,Georgia,serif;padding:12px 14px;border:2px solid #cfd8d6;border-radius:12px;background:#fff;color:#14262a;min-height:52px}}
.choice{{display:flex;flex-wrap:wrap;margin:0 0 18px}}
.choice label{{flex:1 1 200px;margin:4px;padding:14px 16px;border:2px solid #cfd8d6;border-radius:14px;font-weight:500;cursor:pointer}}
.choice input,.chk input{{width:24px;height:24px;vertical-align:middle;margin:0 10px 0 0;accent-color:#b5302a}}
.pick{{border:2px solid #cfd8d6;border-radius:14px;padding:12px 16px;margin:0 0 18px}}
.pick .chk{{display:block;font-weight:500;margin:8px 0 6px}}
.pick select{{margin:0 0 8px}}
.send{{background:#0d4650;color:#fff;border-color:#0d4650;width:100%;font-size:21px;min-height:56px}}
.send[disabled]{{opacity:.5}}
.msg{{margin:14px 0 0;font-size:19px;color:#3f5357}}
.done{{display:none;text-align:center;padding:28px 18px;border:2px solid #e3a72f;border-radius:18px;background:#fff}}
.done h3{{font-size:32px;margin-bottom:8px}}
.contact{{border-top:1px solid #dfe4e2;text-align:center}}
.num{{font:500 30px Lora,Georgia,serif;white-space:nowrap;margin:6px 0 16px}}
.contact .btn{{margin:4px}}
.foot{{background:#0a3940;color:#e6eeed;text-align:center;font-size:20px;font-style:italic;padding:32px 18px}}
.hp{{position:absolute;left:-5000px}}
#fw{{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:0}}
.hero>*{{position:relative;z-index:1}}.hero>#fw{{position:absolute;z-index:0}}
html.rv .reveal{{opacity:0;transform:translateY(22px);transition:opacity .8s ease,transform .8s ease}}
html.rv .reveal.in{{opacity:1;transform:none}}
.orn{{display:block;width:220px;max-width:70%;height:auto;margin:0 auto 22px}}
.orn-l{{margin:0 0 22px;max-width:220px}}
.orn .ln{{fill:none;stroke:#e3a72f;stroke-width:1.5;stroke-linecap:round}}
html.rv .reveal .orn .ln{{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 1.1s .3s ease}}
html.rv .reveal.in .orn .ln{{stroke-dashoffset:0}}
html.rv .reveal .orn .bd{{transform:scale(0);transform-box:fill-box;transform-origin:center;transition:transform .5s cubic-bezier(.3,1.5,.5,1)}}
html.rv .reveal.in .orn .bd{{transform:scale(1)}}
html.rv .reveal.in .orn .b1{{transition-delay:.9s}}html.rv .reveal.in .orn .b2{{transition-delay:1s}}html.rv .reveal.in .orn .b3{{transition-delay:1.1s}}
@media (prefers-reduced-motion:reduce){{html.rv .reveal{{opacity:1;transform:none}}}}
@media (min-width:700px){{.names{{font-size:62px}}.arch{{width:340px}}h2{{font-size:44px}}.band{{padding:80px 24px}}.couple{{font-size:42px!important}}.who{{font-size:30px!important}}}}
</style>
</head>
<body>
<header class="hero">
  <canvas id="fw" aria-hidden="true"></canvas>
  <div class="bism" lang="ar" dir="rtl">بِسْمِ ٱللَّٰهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ</div>
  <div class="bism-en">In the name of Allah, the Most Gracious, the Most Merciful</div>
  <svg class="arch" viewBox="0 0 400 540" role="img" aria-label="An arched window looking out at night on a house lit with string lights and hung with marigold garlands">{scene()}</svg>
  <h1 class="names">{GROOM}<span class="amp">&amp;</span>{BRIDE}</h1>
  <p class="dates">{dates}</p>
</header>

<section class="band inv reveal">
  {ORN}
  <p class="who">Mrs. Nurun Nahar Begum</p>
  <p>And the family of</p>
  <p class="who">Late Iftekhar Uddin Chowdhury</p>
  <hr class="sep">
  <p>Humbly request the honour of your presence and blessings {invite_line}</p>
  <p class="couple">{GROOM}</p>
  <p>With</p>
  <p class="couple">{BRIDE}</p>
  <p>Daughter of</p>
  <p class="who">Late Safat Ibrahim &amp;<br>Mrs. Rifat Sharmin</p>
</section>

<section class="band cd reveal" id="cd" style="display:none" aria-live="polite">
  <p class="cd-label" id="cdLabel"></p>
  <div class="cd-row" id="cdRow"></div>
</section>

<section class="band reveal">
  <div class="wrap">
    {ORN}
    <h2 style="text-align:center">{'The celebrations' if full else 'The wedding'}</h2>
    <div class="{grid_cls}">{events_html}</div>
  </div>
</section>

<section class="band note reveal">
  <div class="wrap">
    {ORN_L}
    <h2 style="margin-bottom:22px">A note from our family</h2>
    <p>From Chakaria to Chattogram, our family has always celebrated life's blessings together.</p>
    <p>This December, our circle grows. Tasneef is bringing Radhia home, and with her a whole new family we are delighted to call our own.</p>
    <p>We carry the prayers of both fathers in our hearts, and it would mean the world to share this joy with you.</p>
    <p class="sig">Nurun Nahar Begum<span>With Tahsin and Towsif</span></p>
  </div>
</section>

<section class="band rsvp reveal" id="rsvp">
  <div class="wrap">
    {ORN_L}
    <h2>RSVP</h2>
    <p class="msg" style="margin-bottom:22px">Please reply as early as you can so we can plan seating.</p>
    <noscript><p>To reply, please send a WhatsApp message to {CONTACT_NAME} at <a href="{wa_noscript}">{CONTACT_SHOW}</a>.</p></noscript>
    <form id="rf" novalidate>
      <label class="field">Your name<input id="fName" name="name" autocomplete="name" placeholder="Full name" required></label>
      <label class="field">Mobile number (optional)<input id="fPhone" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder="01XXXXXXXXX"></label>
      <div class="choice" role="radiogroup" aria-label="Will you attend?">
        <label><input type="radio" name="att" value="Yes" checked> Yes, inshaAllah</label>
        <label><input type="radio" name="att" value="No"> Sorry, can't make it</label>
      </div>
      <div class="pick" id="pick">
        <label class="chk"><input type="checkbox" id="cWed" name="wed" checked> Wedding · 22 Dec</label>
        <select id="nWed" aria-label="Guests for the wedding"></select>{rec_pick}
      </div>
      <label class="field">Message (optional)<textarea id="fMsg" name="message" rows="3" placeholder="A prayer, a wish, or anything we should know"></textarea></label>
      <input class="hp" id="fWeb" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn send" type="submit" id="sendBtn">Send RSVP</button>
      <p class="msg" id="rHint"></p>
    </form>
    <div class="done" id="done" role="status">
      <h3>Thank you!</h3>
      <p id="doneTxt">We've received your reply.</p>
      <button class="btn" type="button" id="again">Send another reply</button>
    </div>
  </div>
</section>

<section class="band contact reveal">
  <p class="msg">For directions or any questions, please contact</p>
  <h3 style="font-size:26px;margin-top:8px">{CONTACT_NAME}</h3>
  <p class="num">{CONTACT_SHOW}</p>
  <a class="btn" href="tel:{CONTACT_TEL}">Call</a>
  <a class="btn" href="https://wa.me/{CONTACT_TEL.lstrip('+')}" target="_blank" rel="noopener">WhatsApp</a>
</section>
<footer class="foot">With prayers and gratitude 🤲</footer>

<script>
(function(){{
var EV={js_events};
var SHEET_URL={json.dumps(SHEET_URL)};
var VERSION={json.dumps('wedding+reception' if full else 'wedding-only')};
var WA={json.dumps(CONTACT_TEL.lstrip('+'))};
function $(id){{return document.getElementById(id);}}
function pad(n){{return (n<10?'0':'')+n;}}
/* countdown */
var cd=$('cd'),row=$('cdRow'),lab=$('cdLabel');
function tick(){{
  var now=Date.now(),next=null;
  for(var i=0;i<EV.length;i++){{if(Date.parse(EV[i].iso)+3*3600e3>now){{next=EV[i];break;}}}}
  if(!next){{cd.style.display='none';return;}}
  cd.style.display='block';
  var d=Date.parse(next.iso)-now;
  if(d<=0){{lab.textContent='The '+next.name.toLowerCase()+' is happening now';row.innerHTML='';return;}}
  lab.textContent='Counting down to the '+next.name.toLowerCase();
  var u=[[864e5,'Days'],[36e5,'Hours'],[6e4,'Minutes'],[1e3,'Seconds']],h='';
  for(var j=0;j<u.length;j++){{var v=Math.floor(d/u[j][0]);d-=v*u[j][0];h+='<div><b>'+pad(v)+'</b><span>'+u[j][1]+'</span></div>';}}
  row.innerHTML=h;
}}
if(!isNaN(Date.parse('2026-12-22T19:30:00+06:00'))){{tick();setInterval(tick,1000);}}
/* RSVP */
var opts='';for(var i=1;i<=12;i++)opts+='<option value="'+i+'">'+i+(i>1?' guests':' guest')+'</option>';
$('nWed').innerHTML=opts; if($('nRec'))$('nRec').innerHTML=opts;
var f=$('rf');
function att(){{var r=f.querySelectorAll('input[name=att]');for(var i=0;i<r.length;i++)if(r[i].checked)return r[i].value;return 'Yes';}}
function sync(){{$('pick').style.display=att()==='Yes'?'block':'none';}}
f.addEventListener('change',sync);sync();
function collect(){{
  var yes=att()==='Yes';
  return {{name:$('fName').value.replace(/^\\s+|\\s+$/g,''),phone:$('fPhone').value.replace(/^\\s+|\\s+$/g,''),attending:att(),
    wedding:(yes&&$('cWed').checked)?$('nWed').value:'0',
{js_rec_field}    message:$('fMsg').value.replace(/^\\s+|\\s+$/g,''),version:VERSION,website:$('fWeb').value}};
}}
function waText(d){{
  var t='Assalamu Alaikum! RSVP for Tasneef & Radhia\\nName: '+d.name+'\\nAttending: '+d.attending;
  if(d.attending==='Yes'){{t+='\\nWedding (22 Dec): '+d.wedding;{js_rec_wa}}}
  if(d.message)t+='\\nMessage: '+d.message;return t;
}}
function done(txt){{f.style.display='none';$('done').style.display='block';$('doneTxt').textContent=txt;}}
$('again').addEventListener('click',function(){{f.reset();sync();$('done').style.display='none';f.style.display='block';$('rHint').textContent='';}});
f.addEventListener('submit',function(ev){{
  ev.preventDefault();var d=collect(),hint=$('rHint');
  if(!d.name){{hint.textContent='Please write your name.';$('fName').focus();return;}}
  if(d.attending==='Yes'&&d.wedding==='0'{js_rec_check}){{hint.textContent='Please tick at least one event.';return;}}
  var waUrl='https://wa.me/'+WA+'?text='+encodeURIComponent(waText(d));
  if(!SHEET_URL||!window.fetch){{hint.innerHTML='';var a=document.createElement('a');a.href=waUrl;a.target='_blank';a.rel='noopener';a.className='btn';a.textContent='Send this reply on WhatsApp';hint.appendChild(a);return;}}
  var btn=$('sendBtn');btn.disabled=true;btn.textContent='Sending…';
  var body=[];for(var k in d)body.push(encodeURIComponent(k)+'='+encodeURIComponent(d[k]));
  fetch(SHEET_URL,{{method:'POST',mode:'no-cors',headers:{{'Content-Type':'application/x-www-form-urlencoded'}},body:body.join('&')}})
   .then(function(){{done(d.attending==='Yes'?'We’ve noted your reply, '+d.name+'. We look forward to seeing you.':'We’ve noted your reply, '+d.name+'. You will be missed, and we are grateful for your prayers.');}})
   .catch(function(){{hint.innerHTML='Could not send just now. ';var a=document.createElement('a');a.href=waUrl;a.target='_blank';a.rel='noopener';a.textContent='Send it on WhatsApp instead';hint.appendChild(a);}})
   .then(function(){{btn.disabled=false;btn.textContent='Send RSVP';}});
}});
}})();
</script>
<script>
(function(){{
var d=document.documentElement;if(d.className.indexOf(' rv')<0||!window.IntersectionObserver)return;
var els=document.querySelectorAll('.reveal');
function show(el){{if(el&&el.classList)el.classList.add('in');}}
var io=new IntersectionObserver(function(es){{window.__rv=true;for(var i=0;i<es.length;i++){{if(es[i].isIntersecting){{show(es[i].target);io.unobserve(es[i].target);}}}}}},{{rootMargin:'0px 0px -8% 0px',threshold:0.06}});
for(var i=0;i<els.length;i++)io.observe(els[i]);
function hash(){{var t=location.hash&&document.getElementById(location.hash.slice(1));if(t&&t.closest)show(t.closest('.reveal'));}}
hash();window.addEventListener('hashchange',hash);
}})();
</script>
<script>
(function(){{
var c=document.getElementById('fw');if(!c||!c.getContext||!window.requestAnimationFrame)return;
if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var x=c.getContext('2d'),dpr=Math.min(window.devicePixelRatio||1,2),W=0,H=0,P=[];
var cols=['#e3a72f','#f7c531','#f08a1c','#f6e7c1','#ffd77d','#e9a86a'];
function size(){{W=c.offsetWidth;H=c.offsetHeight;c.width=W*dpr;c.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0);}}
size();window.addEventListener('resize',size);
function burst(){{
  var cx=W*(.1+Math.random()*.8),cy=H*(.06+Math.random()*.3),n=22+Math.floor(Math.random()*12);
  var col=cols[Math.floor(Math.random()*cols.length)],sp=(W<500?1.1:1.6)+Math.random()*1.2;
  for(var i=0;i<n;i++){{var a=Math.PI*2*i/n,v=sp*(.75+Math.random()*.4);
    P.push({{x:cx,y:cy,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,c:Math.random()<.25?'#fff4d6':col}});}}
}}
var t0=null,next=0,RUN=8000;
function frame(t){{
  if(t0===null)t0=t;var el=t-t0;
  if(el<RUN&&t>=next){{burst();next=t+(el<2000?380:850+Math.random()*700);}}
  x.clearRect(0,0,W,H);
  for(var i=P.length-1;i>=0;i--){{var p=P[i];p.x+=p.vx;p.y+=p.vy;p.vy+=.022;p.vx*=.986;p.vy*=.986;p.l-=.013;
    if(p.l<=0){{P.splice(i,1);continue;}}
    x.globalAlpha=p.l;x.fillStyle=p.c;x.beginPath();x.arc(p.x,p.y,1.7,0,6.2832);x.fill();}}
  x.globalAlpha=1;
  if(el<RUN||P.length)requestAnimationFrame(frame);else x.clearRect(0,0,W,H);
}}
requestAnimationFrame(frame);
}})();
</script>
</body>
</html>
"""


def main():
    os.makedirs(OUT + "/" + FULL_SLUG, exist_ok=True)
    open(OUT + "/index.html", "w").write(page("wedding"))
    open(OUT + "/" + FULL_SLUG + "/index.html", "w").write(page("full"))
    open(OUT + "/robots.txt", "w").write("User-agent: *\nDisallow: /\n")
    print("built", OUT, "| BASE_URL", BASE_URL, "| SHEET_URL", SHEET_URL or "(none)")


if __name__ == "__main__":
    main()
