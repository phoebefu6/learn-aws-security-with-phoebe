"""The AWS lab: be the thief, then the defender. Each step is one command. It needs only Python 3 and the AWS CLI:

    python3 lab.py letters      put three invented letters into the bucket
    python3 lab.py steal        make a key for the test user, and save it as if somebody had copied it
    python3 lab.py borrow       as the thief: borrow the role with this key
    python3 lab.py read         as the thief: open a letter with the borrowed login
    python3 lab.py key off      as the defender: switch off the key (or: key on)
    python3 lab.py revoke       as the defender: stop all older logins of the role, and measure the time
    python3 lab.py history      what does the free history know?
    python3 lab.py files        what does the log of file events know?
    python3 lab.py lock         switch off the KMS key, and try to open a letter as yourself
    python3 lab.py unlock       switch it on again
    python3 lab.py remove       delete everything that this lab made

Use only your own test account. The thief's key works only for this lab, and its file never leaves this folder.
Brackenhall Clinics is a constructed example.
"""
import gzip
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
STACK, USER, ROLE, REGION = "brackenhall-security-lab", "brackenhall-lab-printer", "brackenhall-lab-reader", "us-east-1"
LOOT = HERE / "data" / "thief.json"          # the key and the borrowed login of the thief
PAUSE = float(os.environ.get("PAUSE", "2"))
LETTERS = {"L-1001.txt": "Dear patient, your visit is on Monday. (invented)", "L-1002.txt": "Dear patient, please call us. (invented)", "L-1003.txt": "Dear patient, your test is normal. (invented)"}


def run(*words: str, login: dict | None = None) -> subprocess.CompletedProcess:
    """One AWS CLI command, as yourself or with the login of the thief."""
    env = dict(os.environ)
    if login:
        for name in ("AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_SESSION_TOKEN"):
            env.pop(name, None)
        env |= {"AWS_ACCESS_KEY_ID": login["AccessKeyId"], "AWS_SECRET_ACCESS_KEY": login["SecretAccessKey"]}
        if "SessionToken" in login:
            env["AWS_SESSION_TOKEN"] = login["SessionToken"]
    return subprocess.run(["aws", *words, "--region", REGION, "--output", "json"], capture_output=True, text=True, env=env)


def aws(*words: str):
    """As yourself. Print the error of AWS and stop if it fails."""
    done = run(*words)
    if done.returncode:
        sys.exit(f"{' '.join(words[:2])} did not work:\n{done.stderr.strip()}")
    return json.loads(done.stdout) if done.stdout.strip().startswith("{") else done.stdout


def stack() -> dict:
    found = aws("cloudformation", "describe-stacks", "--stack-name", STACK)["Stacks"][0]["Outputs"]
    return {output["OutputKey"]: output["OutputValue"] for output in found}


def loot() -> dict:
    if not LOOT.exists():
        sys.exit("There is no stolen key yet. Run: python3 lab.py steal")
    return json.loads(LOOT.read_text())


def save(new: dict) -> None:
    LOOT.parent.mkdir(exist_ok=True)
    LOOT.touch(mode=0o600)
    LOOT.write_text(json.dumps(new))


def why(done: subprocess.CompletedProcess) -> str:
    """The reason in the last line of the error."""
    return done.stderr.strip().split("\n")[-1]


def open_letter(login: dict | None, bucket: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "letter.txt"
        done = run("s3api", "get-object", "--bucket", bucket, "--key", "L-1001.txt", str(target), login=login)
        done.letter = target.read_text() if done.returncode == 0 else ""
        return done


def letters() -> None:
    bucket = stack()["Letters"]
    with tempfile.TemporaryDirectory() as folder:
        for name, text in LETTERS.items():
            (Path(folder) / name).write_text(text)
            aws("s3api", "put-object", "--bucket", bucket, "--key", name, "--body", str(Path(folder) / name))
    print(f"{len(LETTERS)} letters are in the bucket.")


def steal() -> None:
    if aws("iam", "list-access-keys", "--user-name", USER)["AccessKeyMetadata"]:
        sys.exit("The test user has a key already. Go on with: python3 lab.py borrow")
    key = aws("iam", "create-access-key", "--user-name", USER)["AccessKey"]
    save({"key": {name: key[name] for name in ("AccessKeyId", "SecretAccessKey")}})
    print(f"Stolen: {key['AccessKeyId'][:8]}... It starts with AKIA, so it works until somebody switches it off.")
    print("Wait ten seconds before you use it. A new key needs a moment.")


def borrow() -> None:
    mine = loot()
    done = run("sts", "assume-role", "--role-arn", stack()["Role"], "--role-session-name", "thief", login=mine["key"])
    if done.returncode:
        sys.exit(f"Refused. {why(done)}")
    login = json.loads(done.stdout)["Credentials"]
    save({**mine, "login": login})
    print(f"Borrowed: {login['AccessKeyId'][:8]}... It ends by itself at {login['Expiration']}.")


def read() -> None:
    if "login" not in loot():
        sys.exit("The thief has no login yet. Run: python3 lab.py borrow")
    done = open_letter(loot()["login"], stack()["Letters"])
    print(f"The thief reads: {done.letter}" if done.returncode == 0 else f"Refused. {why(done)}")


def key(state: str) -> None:
    if state not in ("on", "off"):
        sys.exit("Say: key off, or: key on")
    aws("iam", "update-access-key", "--user-name", USER, "--access-key-id", loot()["key"]["AccessKeyId"], "--status", "Active" if state == "on" else "Inactive")
    print(f"The key is {state}. Give it some seconds. Then try both: python3 lab.py borrow, and python3 lab.py read")


def revoke() -> None:
    """The same rule that the button "Revoke active sessions" adds. Then ask again and again until the door is closed."""
    until = (datetime.now(timezone.utc) + timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rule = {"Version": "2012-10-17", "Statement": [{"Effect": "Deny", "Action": "*", "Resource": "*", "Condition": {"DateLessThan": {"aws:TokenIssueTime": until}}}]}
    login, bucket = loot().get("login"), stack()["Letters"]
    if not login:
        sys.exit("The thief has no login yet. Run: python3 lab.py borrow")
    before = open_letter(login, bucket)
    if before.returncode:
        sys.exit(f"The thief cannot read at the moment, so there is nothing to measure. Borrow a new login first. {why(before)}")
    aws("iam", "put-role-policy", "--role-name", ROLE, "--policy-name", "AWSRevokeOlderSessions", "--policy-document", json.dumps(rule))
    begin, closed, count = time.time(), 0, 0
    while closed < 5 and time.time() - begin < 300:   # five refusals in a row: not every server of AWS knows the rule at once
        done, count = open_letter(login, bucket), count + 1
        refused = "AccessDenied" in done.stderr     # any other error is not an answer
        if refused and not closed:
            first = time.time() - begin
        closed = closed + 1 if refused else 0
        time.sleep(PAUSE)
    print(f"Refused after about {first:.0f} seconds, and it stayed closed. Asked {count} times." if closed == 5 else "Still open after five minutes. Look at the role in the console.")


def history() -> None:
    since = (datetime.now(timezone.utc) - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    total = {}
    for name in ("AssumeRole", "UpdateAccessKey", "PutRolePolicy", "Decrypt", "GetObject"):
        events = aws("cloudtrail", "lookup-events", "--lookup-attributes", f"AttributeKey=EventName,AttributeValue={name}", "--start-time", since)["Events"]
        mine = [json.loads(event["CloudTrailEvent"]) for event in events]
        mine = [event for event in mine if "brackenhall-" in json.dumps(event)]
        total[name] = len(mine)
        print(f"{name}: {len(mine)}")
        for event in sorted(mine, key=lambda event: event["eventTime"])[-4:]:
            context = (event.get("requestParameters") or {}).get("encryptionContext") or {}
            what = event.get("errorCode") or context.get("aws:s3:arn", "").split(":::")[-1] or "ok"
            print(f"  {event['eventTime'][11:19]}  {event['userIdentity'].get('arn', '').split(':')[-1]:<48}{what}")
    if not total["AssumeRole"]:
        print("New events need some minutes. Drink a coffee and ask again.")


def files() -> None:
    bucket = stack()["Logs"]
    names = [item["Key"] for item in (aws("s3api", "list-objects-v2", "--bucket", bucket) or {}).get("Contents", []) if "/CloudTrail/" in item["Key"] and item["Key"].endswith(".gz")]
    found = []
    with tempfile.TemporaryDirectory() as folder:
        for name in names:
            target = Path(folder) / "log.gz"
            aws("s3api", "get-object", "--bucket", bucket, "--key", name, str(target))
            found += json.loads(gzip.decompress(target.read_bytes()))["Records"]
    reads = sorted((event for event in found if event["eventName"] == "GetObject"), key=lambda event: event["eventTime"])
    for event in reads:
        print(f"{event['eventTime'][11:19]}  {event['sourceIPAddress']:<18}{event['userIdentity'].get('arn', '').split(':')[-1]:<48}{event['requestParameters']['key']:<14}{event.get('errorCode', 'ok')}")
    print(f"{len(reads)} times, somebody tried to open a letter." if reads else "Nothing yet. AWS writes the files after about five minutes on average.")


def lock() -> None:
    box = stack()
    aws("kms", "disable-key", "--key-id", box["Key"])
    begin = time.time()
    while time.time() - begin < 300:
        done = open_letter(None, box["Letters"])
        if "KMS" in done.stderr:
            print(f"After about {time.time() - begin:.0f} seconds, you cannot open your own letter. {why(done)}")
            return
        time.sleep(PAUSE)
    print("Still open after five minutes. Look at the key in the console.")


def unlock() -> None:
    box = stack()
    aws("kms", "enable-key", "--key-id", box["Key"])
    print("The key is on. Letters open again after a moment.")


def remove() -> None:
    """You can run it again if AWS stops in the middle: steps that are done already do nothing."""
    box = stack()
    run("cloudtrail", "stop-logging", "--name", "brackenhall-lab")
    keys = run("iam", "list-access-keys", "--user-name", USER)
    for one in json.loads(keys.stdout)["AccessKeyMetadata"] if keys.returncode == 0 else []:
        aws("iam", "delete-access-key", "--user-name", USER, "--access-key-id", one["AccessKeyId"])
        print("deleted the thief's key")
    run("iam", "delete-role-policy", "--role-name", ROLE, "--policy-name", "AWSRevokeOlderSessions")
    for bucket in (box["Letters"], box["Logs"]):
        run("s3", "rm", f"s3://{bucket}", "--recursive")
    print("emptied both buckets")
    aws("cloudformation", "delete-stack", "--stack-name", STACK)
    aws("cloudformation", "wait", "stack-delete-complete", "--stack-name", STACK)
    LOOT.unlink(missing_ok=True)
    print("deleted the stack. AWS keeps the KMS key for seven more days, without cost, and then it is gone.")


if __name__ == "__main__":
    steps = {f.__name__: f for f in (letters, steal, borrow, read, key, revoke, history, files, lock, unlock, remove)}
    word, rest = (sys.argv[1] if sys.argv[1:] else ""), sys.argv[2:]
    if word not in steps or len(rest) != (word == "key"):
        sys.exit(__doc__)
    steps[word](*rest)
