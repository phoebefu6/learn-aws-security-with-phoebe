"""Landing page."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pagelib import *
style_css = "<style>" + (ROOT/"materials/landing.css").read_text() + "</style>"
G,Y,O,R = "#34D399","#FBBF24","#FB923C","#F87171"
S = [
 ("🗝️",O,"stretch","Follow a stolen key from role to role, and make the way shorter without breaking the nightly job.","Find everything that the key of a printer can reach",["Who says yes?","From role to role","Fewer rights"]),
 ("👣",O,"stretch","Find a visitor between the normal jobs of a night, and say what a log can never tell you.","42 events of one night, and one visitor who does not belong",["Which logs exist","Signs of a thief","An alarm that arrives"]),
 ("🔐",O,"stretch","Find out who can really open a file, and what is lost when a key is deleted.","Six files, four keys, and a backup that dies next week",["Two locks","Off or deleted","Copies that stay"]),
 ("🚪",O,"stretch","Stop somebody who guesses passwords without locking out a whole clinic. Then limit an AI assistant.","Five rules, one thief, and 60 people behind one address",["The front door","Across and out","AI assistants"]),
 ("🏛️",O,"stretch","Write one limit for seven accounts, and test it on last month's calls before you switch it on.","Four versions of one rule, and who would call you on Monday",["Limits from above","Test it first","Notice and prove"]),
 ("🚨",R,"capstone","One hour of that morning: save evidence, close the doors in the right order, and tell the truth.","A 60-minute live incident, with news while you work",["A plan","The right order","Five true sentences"]),
]
cards = "".join(f'''<a class="course-card" href="courses/{PAGES[i][0]}" style="--diff:{d}"><span class="cicon">{ic}</span><span class="cnum">Session {i+1} · {lv}</span><h3>{PAGES[i][1]}</h3><p>{p}</p><p><strong>Drill:</strong> {dr}.</p>{'<span class="meta"><span class="pill amber">▶ Start here</span></span>' if i==0 else ''}</a>
''' for i,(ic,d,lv,p,dr,_) in enumerate(S))
cards = cards.strip() + f'''
<a class="course-card" href="courses/{LAB[0]}" style="--diff:{R}"><span class="cicon">☁️</span><span class="cnum">AWS lab · after session 6</span><h3>Be the thief, then the defender</h3><p>Steal your own test key, borrow a role, and switch the key off. Then measure how long the thief stays inside.</p><p><strong>You need:</strong> an AWS account, about 60 minutes and probably less than $1.</p><span class="meta"><span class="pill amber">☁️ real AWS</span></span></a>
'''
mm = {"title":"AWS Security\nin Depth","centerColor":C["deep"],"sessions":[{"label":lab,"href":"courses/"+PAGES[i][0],"color":s[1],"concepts":[{"label":c,"href":"courses/"+PAGES[i][0]+f"#part-{k+1}"} for k,c in enumerate(s[5])]} for i,(s,lab) in enumerate(zip(S,["What could\nit reach?","Would you\nhave noticed?","The key to\nthe letters","In, across\nand out","One rule for\nevery account","The key\nis out"]))]}
def path(name, ns, why):
    a = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{PAGES[n-1][0]}">{n}</a>' for n in ns)
    return f'<div class="path"><b>{name}</b>{a}<span style="font-size:.82rem;color:var(--muted)">{why}</span></div>'
desc = "Six sessions and one AWS lab about one stolen key: what it reaches, who notices, two locks, limits for many accounts, and the first hour of an incident. Practice for the AWS Security Specialty exam. Free, by Phoebe Fu."
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="AWS Security in Depth with Phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/">
<meta property="og:image" content="{base}{SLUG}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<!-- social:end -->
<title>AWS Security in Depth with Phoebe</title>
<link rel="stylesheet" href="assets/style.css{V}">
{style_css}
</head>
<body>
<header class="masthead"><div class="wrap">
<div class="eyebrow">Learn with Phoebe · Security on AWS</div>
<h1>AWS Security <span class="accent">in Depth</span></h1>
<p class="sub">Somebody finds an AWS key on the internet. You switch it off at nine in the morning, and the thief is still inside. Practise the whole story: what a key can reach, how you notice, which doors you close first, and what you may say to the people whose letters were in there.</p>
<div class="stats-row"><div class="stat"><b data-count="6">6</b><span>sessions</span></div><div class="stat"><b data-count="6">6</b><span>Python drills</span></div><div class="stat"><b data-count="1">1</b><span>AWS lab</span></div><div class="stat"><b data-count="60">60</b><span>minute live incident</span></div></div>
</div></header>
<main class="wrap">
<section class="section"><div class="paths" style="margin-top:0"><h2>The six sessions 🎯</h2>
<p class="plede"><strong>Brackenhall Clinics</strong>, a constructed group of four clinics, loses one key on a night in July. All six sessions look at this night, or at what the clinics change after it. Each session takes 45 minutes: 15 of ideas, a 25-minute Python drill and a short quiz. The last drill is a live incident of one hour. You need basic Python. You need an AWS account only for the lab.</p></div>
<div class="course-grid">
{cards}</div>
<div class="diff-legend"><span><i style="background:{G}"></i>foundations</span><span><i style="background:{Y}"></i>core</span><span><i style="background:{O}"></i>stretch</span><span><i style="background:{R}"></i>capstone</span></div></section>
<section class="section"><div class="paths"><h2>Choose your path 🗺️</h2><p class="plede">New to this? Go in order. Short of time? Choose the row that fits.</p>
{path("🧭 The whole way",[1,2,3,4,5,6],"in order, with the AWS lab at the end")}
{path("🔑 We found a key on the internet",[1,6],"what it reaches, and the first hour")}
{path("🏢 A customer asks: is it safe?",[2,3,5],"logs, locks and limits that you can show")}
{path("🎤 An interview next week",[1,4,6],"roles, the front door, a live incident")}
</div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>Your passport 🎫</h2><p class="plede">Answer all three quiz questions in a session to stamp it. Stamps are saved in this browser only.</p></div><div class="pp-strip"></div></section>
<section class="section"><div class="not-this"><h3>Looking for something else? 🧭</h3><table class="clean">
<tr><th>If you want to</th><th>Go here</th></tr>
<tr><td>Learn AWS from the start: users, roles, networks</td><td>{lk("learn-aws-foundation-with-phoebe","AWS Foundation")}</td></tr>
<tr><td>Learn security in general, without AWS</td><td>{lk("learn-cyber-security-with-phoebe","Cyber Security")}</td></tr>
<tr><td>Practise incidents as a data team</td><td>{lk("learn-data-incident-response-with-phoebe","Incident Response for Data Teams")}</td></tr>
<tr><td>Test an AI assistant by attacking it</td><td>{lk("learn-ai-red-team-with-phoebe","AI Red Team")}</td></tr>
<tr><td>Share data safely between two companies</td><td>{lk("learn-cross-account-data-sharing-with-phoebe","Cross-Account Data Sharing")}</td></tr></table></div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>What is real here 🧾</h2></div><table class="clean">
<tr><th>What</th><th>Status</th></tr>
<tr><td>AWS facts and prices</td><td><strong>Read on AWS's own pages</strong> on 26 December 2026. They change often</td></tr>
<tr><td>Brackenhall Clinics</td><td><strong>Constructed</strong> for teaching. No real clinic or patient, and nothing here is legal advice</td></tr>
<tr><td>The numbers in the drills</td><td><strong>Really computed</strong> from that data. Every drill comes with tests and a worked answer</td></tr>
<tr><td>The AWS lab</td><td><strong>Not run on a real account yet.</strong> All steps were tested on a laptop, with a stand-in for AWS</td></tr>
<tr><td>The exam (SCS-C03)</td><td><strong>These sessions are not enough to pass.</strong> Certificates, hybrid networks, logins for customers and several security services are only touched or missing. Use AWS's exam guide and its official practice questions too. This is not a product of AWS</td></tr></table></section>
<section class="section mm-section"><h2>The knowledge map 🧠</h2><p class="mm-lede">Point at a session to highlight its ideas. Click any box to go there.</p><div class="mm-wrap"><div id="mindmap"></div></div></section>
<footer class="pagefoot"><span>{SLUG} · by Phoebe Fu</span><span>📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span></footer>
</main>
<script>window.MINDMAP_DATA = {json.dumps(mm)};</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js{V}"></script>
</body>
</html>
'''
(ROOT/"index.html").write_text(html); print("index")
