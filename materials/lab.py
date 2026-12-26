"""The AWS lab guide. Uses the session page frame, with the session parts taken out."""
import re
import pagelib
from pagelib import *
code = lambda label, c: f'<div class="prompt-box good"><span class="label">★ {label}</span>{esc(c)}</div>'
f1 = fig("ga", 356, "The lab. The thief has the key of a test user, borrows a role with it and opens a letter. The letter is locked with a KMS key. Each step leaves a line: borrowing a role and using the KMS key in the free history, opening the file in the log of file events.",
 "the lab: one thief, one letter, and two places where you find the traces",
 R(24,40,140,64,C["soft"])+R(236,40,150,64)+R(458,40,150,64)+R(690,40,150,64,C["warm"])+R(458,154,150,64,C["w50"])+R(236,266,604,64,C["t50"])
 +A("ga","M168 72 L230 72")+A("ga","M390 72 L452 72")+A("ga","M612 72 L684 72")+A("ga","M311 108 L311 260",True)+A("ga","M533 108 L533 148",True)+A("ga","M765 108 L765 260",True),
 T("gaH",40,68,"Stolen key")+T("gaS",40,88,"you switch it off")+T("gaH",252,68,"Borrowed role")+T("gaS",252,88,"you stop it")+T("gaH",474,68,"A letter")+T("gaS",474,88,"invented, in S3")+T("gaH",706,68,"KMS key")+T("gaS",706,88,"you switch it off")
 +T("gaH",474,182,"File events")+T("gaS",474,202,"who opened it")+T("gaH",252,294,"Free history")+T("gaS",252,314,"who borrowed the role, who used the KMS key, and never who opened the file")+T("gaA",24,192,"DASHED: A LINE IN A LOG"),25)
SIGNIN = "aws --version\naws login\naws sts get-caller-identity"
DEPLOY = "aws cloudformation deploy --stack-name brackenhall-security-lab \\\n  --template-file template.yaml --capabilities CAPABILITY_NAMED_IAM \\\n  --region us-east-1\npython3 lab.py letters"
desc = "Steal your own AWS test key, borrow a role, and switch the key off. Then measure how long the borrowed login still works, and find the traces. About 60 minutes, probably under one dollar."
body = intro("In session 6, you closed doors on paper. AWS's pages say that a borrowed login goes on after you switch off the key. In this lab you see it yourself. You are both people: first the thief, and then the person who was called at 09:00.",
 "Your own three numbers: how long the login lived without its key, how fast AWS closed the door, and how late the log arrived.")
body += sec("prepare","Before the lab","Prepare your account","",f'''<p class="lede">If you did the lab in {lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}, use the same account. If not, do its section &quot;Prepare your account&quot; first. Plan about 60 minutes. This guide has not been timed yet.</p>
<div class="callout tip"><p><strong>Which AWS sign-up do you have?</strong> This lab uses the region <code>us-east-1</code>. AWS now has two ways to sign up, and the simple one, &quot;Sign up for AWS (new)&quot;, does not offer this region. For a new account, choose <a href="https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html">Sign up for AWS (advanced) ↗</a>. If you already have the simple one, you can <a href="https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html">activate the advanced features ↗</a>. But this needs the Paid plan, and it removes your spend limit, so set a budget alert first.</p></div>
{card("live","1. Only in your own test account",1,"<p>You attack only a test user that you make yourself. Do not use an account of your company, and no account with real data. The stolen key can do one thing: borrow one role that opens three invented letters. It is stored in the file <code>lab/data/thief.json</code>. Never copy this file to another place, and do the last step of the lab today.</p>"," open")}
{card("live","2. What it costs",2,tbl(("Part","Price","This lab"),[("KMS key","$1 a month, counted by the hour","A few hours. It costs nothing while it waits to be deleted"),("File events","$0.10 for 100,000 events","Fewer than 1,000"),("Free history, users and roles","Free",""),("Storage","Cents","Very small files")])+"<p>Probably well under $1. Prices read in December 2026. Check first that your spending alert is still there. If you have none, set one now in the Billing part of the console.</p><p>If your account is on the Free plan and has this region, the lab will probably work.</p>"," open")}
{card("live","3. Your tools",1,"<p>You need the AWS CLI, version 2.32 or later, and Python 3.10 or later. Nothing else to install. Use your own user with administrator rights, not root.</p>"+code("In the lab folder: check, and sign in",SIGNIN)," open")}''')
body += sec("deploy","Step 1","Put the clinic on AWS","",'<p class="lede">One file describes everything: a bucket with a KMS key, a second bucket for the log, a trail, a test user and a role.</p>'+f1+'<div class="steps">'
 +step("<strong>Read <code>template.yaml</code>.</strong> The test user has no rights at all. How can it still borrow the role? You know the answer from session 1.")
 +step("<strong>Deploy it, and add three letters.</strong> Use US East (N. Virginia), because AWS writes the events about users and roles there.","★ In the lab folder",DEPLOY)+'</div>')
body += sec("thief","Step 2","Be the thief","",'<div class="steps">'
 +step("<strong>Steal the key.</strong> The program makes a key for the test user, and saves it as if somebody had copied it.","★ A key that stays","python3 lab.py steal")
 +step("<strong>Borrow the role, and read a letter.</strong> Write down when your login ends.","★ A login that ends","python3 lab.py borrow\npython3 lab.py read")
 +step("<strong>Look at the two names.</strong> One begins with AKIA and the other with ASIA. Which one can you switch off?")+'</div>')
body += sec("off","Step 3","Switch off the key","",'<div class="steps">'
 +step("<strong>Guess first.</strong> You switch off the key now. Can the thief still borrow the role? Can the thief still read?")
 +step("<strong>Switch it off, wait ten seconds, and try both.</strong>","★ 09:00","python3 lab.py key off\npython3 lab.py borrow\npython3 lab.py read")
 +step("<strong>Write it down.</strong> According to AWS, the first is refused and the second still works. Is it so for you? This is the most important minute of the lab.")+'</div>'
 +tip("If the thief can still borrow","A change needs a moment until it has arrived everywhere at AWS. Try again after some seconds, and write down how long it took."))
body += sec("revoke","Step 4","Stop the borrowed login","",'<p class="lede">Read the function <code>revoke</code> in <code>lab.py</code> first. It adds the same rule as the button in the console, and then asks again and again until the thief is refused five times in a row.</p><div class="steps">'
 +step("<strong>Close the door, and measure.</strong>","★ How many seconds?","python3 lab.py revoke")
 +step("<strong>Now make the mistake on purpose.</strong> Switch the key on again, wait a minute, and borrow a new login. Does the rule stop this one too?","★ The wrong order","python3 lab.py key on\npython3 lab.py borrow\npython3 lab.py read")
 +step("<strong>Switch the key off again.</strong> Then say in one sentence why the key has to go first.","★ And off","python3 lab.py key off")+'</div>')
body += sec("traces","Step 5","Look for the traces","",'<p class="lede">You have two logs. The free history was always there. The log of file events is there only because the template switched it on before you came.</p><div class="steps">'
 +step("<strong>Ask the free history.</strong> New events need some minutes. Look at the last line: how many times does <code>GetObject</code> appear?","★ Free, 90 days","python3 lab.py history")
 +step("<strong>Look at <code>Decrypt</code>.</strong> The history does not know that somebody opened a file. But it knows that somebody used your KMS key, and for which file. This works here because the bucket has its own KMS key and no S3 Bucket Key.")
 +step("<strong>Ask the log of file events.</strong> AWS writes it after about five minutes on average. How late was it for you?","★ Switched on before","python3 lab.py files")
 +step("<strong>Compare.</strong> The letters of Brackenhall Clinics had neither a KMS key nor file events in July. What would you have seen then?")+'</div>')
body += sec("lock","Step 6","Lock the letters for everybody","",'<p class="lede">You are the administrator, and you may do everything. Now switch off the KMS key.</p><div class="steps">'
 +step("<strong>Lock.</strong> The program then tries to open a letter as you.","★ Not even you","python3 lab.py lock")
 +step("<strong>Think about it.</strong> This closes all letters in a few moments, for the thief and for the clinic. When would you do it?")
 +step("<strong>Unlock.</strong>","★ Open again","python3 lab.py unlock")+'</div>')
body += sec("remove","Step 7","Remove everything","",'<p class="lede">This deletes the key, the user, the role, the trail, the letters and the logs. It cannot be undone. Copy your numbers first.</p><div class="steps">'
 +step("<strong>Delete it.</strong> If AWS says that a bucket is not empty, a late log file has arrived. Run the command again.","★ All of it","python3 lab.py remove")
 +step("<strong>Check that it is gone.</strong> AWS should answer that the stack does not exist. The KMS key waits for seven days, without cost. The free history keeps its lines for 90 days. Look at Billing again tomorrow.","★ Check","aws cloudformation describe-stacks --stack-name brackenhall-security-lab --region us-east-1")
 +'</div>'+card("self","Extra: GuardDuty",15,"<p>AWS gives 30 days of GuardDuty free for each account and region. But the new way to sign up does not include it, unless you switch on advanced features. So it is not part of this lab. If your account has it, switch it on, choose <strong>Generate sample findings</strong> in its settings, and read three of them. Write down the end of the free time, because after that it costs money.</p>")
 +card("live","Write it down for an interview",10,"<ol><li>You switched off a stolen key. What could the thief still do, and for how long?</li><li>In which order did you close the doors, and what happens in the wrong order?</li><li>Which log showed what, and what would have been missing without it?</li></ol><p>Say that the clinic is invented. The seconds are yours.</p>"))
body += sec("official","Sources covered","What this lab uses, and where it came from","",'<div class="covered">'+"".join(cov(*s) for s in [
 (1,"IAM User Guide","Borrowed logins, stopping older sessions; read 2026-12-26"),
 (1,"AWS CloudTrail and Amazon S3 User Guides","Free history, file events, Decrypt events and S3 Bucket Keys; read 2026-12-26"),
 (1,"AWS KMS Developer Guide and price lists","Switching off and deleting a key; read 2026-12-26"),
 (1,"The template and the program","The template passed AWS's template checker. Every request was checked against AWS's own description of the service, and all steps ran on one Mac with a stand-in for AWS"),
 (0,"The lab on a real account","It has not been run there yet. All times are for you to measure"),
 (1,"Brackenhall Clinics","Constructed example. Never use real patient data")])+'</div>')
body += '<div class="callout next"><span class="nx-pill">Next</span><p>You have done the whole course. Tell a friend in two minutes why switching off a key is not enough. Then go back to the <a href="../index.html">course home</a> and repeat the drill that you liked least.</p></div>'
def frame(page, h1, sub, body, chips, label, time, back, scripts=()):
    """A page outside the six sessions, in the same frame."""
    pagelib.PAGES.append(page)
    shell(7, h1, sub, body[0], chips, "x", body[1], scripts=scripts)
    pagelib.PAGES.pop()
    p = ROOT/"courses"/page[0]; h = p.read_text()
    for a, b in [("Session 7 · ", ""), ("Session 7 of 6", label), ('<span class="chip time">45 min</span>', f'<span class="chip time">{time}</span>'), (f'<a href="{LAB[0]}">Next: {LAB[1]} →</a>', back)]:
        assert a in h, a
        h = h.replace(a, b)
    h, k = re.subn(r'<div class="agenda">.*?</div>\n', "", h, count=1, flags=re.S); assert k
    p.write_text(h.replace(f'<script src="../assets/timer.js{V}"></script>\n', ""))
if __name__ in ("__main__", "<run_path>"):
    frame(LAB, 'AWS lab: be the thief, <span class="accent">then the defender</span>', "Steal your own test key, borrow a role, and switch the key off. Then find out how long the thief stays inside, and which log knows about it.", (desc, body), LEVEL+'<span class="chip audience">Needs your own AWS account</span><span class="chip audience">Probably under $1</span>', "AWS lab", "About 60 min", '<a href="../index.html">Course home →</a>')
