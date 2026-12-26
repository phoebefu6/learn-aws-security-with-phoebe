"""The events for sessions 2 and 6. One story: the key of nightly-print is stolen, 20 July 2026. All invented."""
import csv, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
random.seed(9)
PRINT, HOME, THIEF, INSIDE = "198.51.100.20", "198.51.100.77", "203.0.113.77", "inside AWS"
DAY = "2026-07-20 "
COLS = ["time", "who", "login", "action", "target", "address", "result", "gives"]
def e(time, who, login, action, target, address, result="ok", gives=""): return dict(zip(COLS, (time, who, login, action, target, address, result, gives)))

def night_of(day, address, n):
    """The normal jobs of one night: the printer, the archive, and the function that runs once an hour."""
    r, a = f"ASIA-R{n}", f"ASIA-A{n}"
    out = [e(f"{day} 01:00", "nightly-print", "AKIA-PRINT", "AssumeRole", "letters-reader", PRINT, gives=r), e(f"{day} 01:01", "letters-reader", r, "GetCallerIdentity", "", PRINT)]
    out += [e(f"{day} 03:00", "archive-job", "AKIA-ARCHIVE", "AssumeRole", "letters-archive", INSIDE, gives=a), e(f"{day} 03:01", "letters-archive", a, "ListBuckets", "", INSIDE)]
    return out + [e(f"{day} {h:02d}:35", "new-clinic", f"ASIA-F{n}-{h:02d}", "GetParameter", "next-clinic", INSIDE) for h in range(24)]

past = []
for d in range(5, 19):
    day = f"2026-07-{d:02d}"
    past += night_of(day, PRINT, d)
    if d % 3 == 0:
        past += [e(f"{day} 21:30", "release-bot", "AKIA-RELEASE", "AssumeRole", "letters-release", f"192.0.2.{d}", gives=f"ASIA-L{d}"), e(f"{day} 21:31", "letters-release", f"ASIA-L{d}", "UpdateFunctionCode", "letters-new-clinic", f"192.0.2.{d}")]
    past += [e(f"{day} {random.randint(8, 18):02d}:{random.randint(10, 59)}", "dana", f"ASIA-D{d}", a, t, HOME) for a, t in (("ListUsers", ""), ("ListRoles", ""), ("GetCallerIdentity", ""))]
past += [e("2026-07-08 10:35", "new-clinic", "ASIA-F8-10", a, "print-orchard-road", INSIDE) for a in ("CreateUser", "CreateAccessKey", "PutUserPolicy")]
past.sort(key=lambda x: x["time"])

K, R, L, B = "AKIA-PRINT", "ASIA-R99", "ASIA-L99", "AKIA-NEW"
night = [x for x in night_of("2026-07-20", PRINT, 20) if x["time"] < DAY + "09:00"] + [e("2026-07-19 " + f"{h}:35", "new-clinic", f"ASIA-F19-{h}", "GetParameter", "next-clinic", INSIDE) for h in (20, 21, 22, 23)]
night += [e("2026-07-19 21:30", "release-bot", "AKIA-RELEASE", "AssumeRole", "letters-release", "192.0.2.19", gives="ASIA-L19"), e("2026-07-19 21:31", "letters-release", "ASIA-L19", "UpdateFunctionCode", "letters-new-clinic", "192.0.2.19")]
night += [e("2026-07-19 22:40", "dana", "ASIA-D19", "GetCallerIdentity", "", HOME), e("2026-07-19 22:44", "dana", "ASIA-D19", "CreateBucket", "brackenhall-posters", HOME)]
night += [e(DAY + "03:01", "letters-archive", "ASIA-A20", "ListBuckets", "", INSIDE, "denied")]
F = lambda h: f"ASIA-F20-{h:02d}"
thief = [
 e(DAY + "02:10", "nightly-print", K, "GetCallerIdentity", "", THIEF), e(DAY + "02:11", "nightly-print", K, "ListUsers", "", THIEF, "denied"),
 e(DAY + "02:11", "nightly-print", K, "ListRoles", "", THIEF, "denied"),
 e(DAY + "02:25", "nightly-print", K, "AssumeRole", "letters-reader", THIEF, gives=R), e(DAY + "02:26", "letters-reader", R, "GetCallerIdentity", "", THIEF),
 e(DAY + "02:27", "nightly-print", K, "AssumeRole", "letters-release", THIEF, gives=L), e(DAY + "02:29", "letters-release", L, "ListFunctions", "", THIEF, "denied"),
 e(DAY + "02:31", "letters-release", L, "UpdateFunctionCode", "letters-new-clinic", THIEF),
 e(DAY + "02:35", "new-clinic", F(2), "CreateUser", "print-backup", INSIDE), e(DAY + "02:35", "new-clinic", F(2), "CreateAccessKey", "print-backup", INSIDE, gives=B), e(DAY + "02:35", "new-clinic", F(2), "PutUserPolicy", "print-backup", INSIDE),
 e(DAY + "03:05", "print-backup", B, "GetCallerIdentity", "", THIEF), e(DAY + "03:07", "print-backup", B, "ListUsers", "", THIEF),
 e(DAY + "03:24", "print-backup", B, "PutBucketPolicy", "brackenhall-letters", THIEF),
] + [e(DAY + f"{h:02d}:35", "new-clinic", F(h), "CreateUser", "print-backup", INSIDE, "exists") for h in range(3, 9)]
night = sorted(night + thief, key=lambda x: x["time"])

def save(path, rows, cols=COLS):
    with (ROOT/path).open("w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(rows)
save("starter/session-02/past.csv", past); save("starter/session-02/night.csv", night)

# Session 6: the same night, with the lines joined. "opens" is what the call opened, "until" is when it ends by itself.
C6 = ["time", "who", "login", "action", "target", "address", "result", "opens", "until"]
UNTIL = {R: "14:25", L: "03:27"}
def six(rows):
    out = []
    for x in rows:
        o = x["gives"]
        if x["action"] == "UpdateFunctionCode": o = x["target"]
        if x["action"] == "PutBucketPolicy": o = x["target"]
        login = "letters-new-clinic" if x["who"] == "new-clinic" else x["login"]
        u = UNTIL.get(o, "02:00" if o == "ASIA-R20" else "04:00" if o == "ASIA-A20" else "")
        out.append({**x, "time": x["time"][11:], "login": login, "opens": o, "until": u})
    return out
first = six([x for x in night if x["time"] >= DAY])
second = six([
 e(DAY + "09:06", "nightly-print", K, "AssumeRole", "letters-reader", THIEF, "denied"), e(DAY + "09:08", "letters-reader", R, "GetCallerIdentity", "", THIEF),
 e(DAY + "09:12", "dana", "ASIA-D20", "ListUsers", "", HOME), e(DAY + "09:14", "print-backup", B, "CreateAccessKey", "print-backup", THIEF, gives="AKIA-NEW-2")])
third = six([
 e(DAY + "09:22", "dana", "ASIA-D20", "DeleteAccessKey", "print-backup", HOME), e(DAY + "09:22", "dana", "ASIA-D20", "DeleteUser", "print-backup", HOME),
 e(DAY + "09:24", "print-backup", "AKIA-NEW-2", "ListUsers", "", THIEF, "denied"),
 e(DAY + "09:35", "new-clinic", F(9), "CreateUser", "print-backup", INSIDE), e(DAY + "09:35", "new-clinic", F(9), "CreateAccessKey", "print-backup", INSIDE, gives="AKIA-NEW-3"), e(DAY + "09:35", "new-clinic", F(9), "PutUserPolicy", "print-backup", INSIDE),
 e(DAY + "09:38", "print-backup", "AKIA-NEW-3", "GetCallerIdentity", "", THIEF)])
for n, rows in enumerate((first, second, third), 1): save(f"starter/session-06/events-{n}.csv", rows, C6)
print(len(past), len(night), len(first), len(second), len(third))
