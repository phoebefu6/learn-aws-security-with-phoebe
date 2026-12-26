"""Session 6 drill: the key is out. Live incident, 60 minutes.

Start with brief.md. Open message-2.md at minute 20 and message-3.md at minute 40, not earlier.

events-1.csv  20 July 2026 until 09:00
events-2.csv  until 09:20. For message 2          events-3.csv  until 09:40. For message 3
steps.csv     what your team has done, with the time

A line has: time, who, login, action, target, address, result ("ok", "denied" or "exists"), opens, until
    opens   what the call opened: a new login, a new key, a function with new code, or a bucket with a new policy
    until   when it ends by itself. Empty means: never

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
    python3 drill.py 1      (then 2, then 3: with the events of message 2 and 3)
Brackenhall Clinics is a constructed example, and all events are invented.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).parent
KEY, STOLEN = "AKIA-PRINT", "02:10"


def thiefs_events(events: list[dict], key: str, since: str) -> list[dict]:
    """All events that go back to the stolen key, in order. An event belongs to the thief if its login is

    - the stolen key, at `since` or later, or
    - something that an earlier "ok" event of the thief opened. This can also be a function: see "opens".
    """
    mine, found = {key}, []
    for event in events:
        if event["time"] >= since and event["login"] in mine:
            found.append(event)
            if event["opens"] and event["result"] == "ok":
                mine.add(event["opens"])
    return found


def closed_by(door: dict, step: dict) -> bool:
    """Does this step close this door? A door has "name", "kind", "of" and "since". A step has "time", "do" and "what".

    "switch off"  closes the key with this name                      kind "key",      what = name
    "revoke"      closes the logins of a role, if they began before  kind "login",    what = of
    "restore"     brings back the old code or the old policy         kind "function" or "policy", what = name
    "delete"      closes the keys of a user, if they began before    kind "key",      what = of

    A login or a key that began after the step is a new door, so "revoke" and "delete" do not close it.
    """
    kinds = {"switch off": ["key"], "revoke": ["login"], "restore": ["function", "policy"], "delete": ["key"]}
    if door["kind"] not in kinds[step["do"]]:
        return False
    if step["do"] in ("revoke", "delete"):
        return door["of"] == step["what"] and door["since"] < step["time"]
    return door["name"] == step["what"]


def still_open(doors: list[dict], steps: list[dict], now: str) -> list[dict]:
    """The doors that are open at `now`: they have not ended by themselves, and no step until `now` has closed them.

    A door with "until" "" never ends by itself. At the time "until", the door is closed.
    """
    done = [step for step in steps if step["time"] <= now]
    return [door for door in doors if (not door["until"] or door["until"] > now) and not any(closed_by(door, step) for step in done)]


def plan(doors: list[dict]) -> list[tuple[str, str]]:
    """What to do for these doors, in the right order: [("switch off", "AKIA-PRINT"), ("revoke", "letters-reader"), ...]

    A door that opens other doors has to close first. An older door can open a newer one, so go by "since".
    A key of the user print-backup: ("delete", "print-backup"), because the thief made this user.
    Any other key: ("switch off", name). A login: ("revoke", of). A function or a policy: ("restore", name).
    Each step only once.
    """
    steps = []
    for door in sorted(doors, key=lambda door: door["since"]):
        if door["kind"] == "key":
            step = ("delete", door["of"]) if door["of"] == "print-backup" else ("switch off", door["name"])
        else:
            step = ("revoke", door["of"]) if door["kind"] == "login" else ("restore", door["name"])
        if step not in steps:
            steps.append(step)
    return steps


def answer(question: dict, events: list[dict], logs: set[str]) -> str:
    """What may you say about it? A question has "action" and "log".

    "we cannot know"  the log was not switched on
    "yes"             one of these events has this action, and its result is "ok"
    "no sign of it"   the log was on, and there is no such event
    """
    if question["log"] not in logs:
        return "we cannot know"
    return "yes" if any(event["action"] == question["action"] and event["result"] == "ok" for event in events) else "no sign of it"


# ---- given: the doors, the questions and the report ----
LOGS = {"management events"}   # the log of file reads was never switched on
QUESTIONS = [
    {"text": "Did somebody make a new user?", "action": "CreateUser", "log": "management events"},
    {"text": "Did somebody change who may open the letters?", "action": "PutBucketPolicy", "log": "management events"},
    {"text": "Did somebody switch off a log?", "action": "StopLogging", "log": "management events"},
    {"text": "Did somebody read letters of patients?", "action": "GetObject", "log": "file events"},
    {"text": "Did somebody delete letters?", "action": "DeleteObject", "log": "file events"},
]


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def doors_of(events: list[dict]) -> list[dict]:
    """Given: the stolen key, and everything that the thief's events opened."""
    kinds = {"AssumeRole": "login", "CreateAccessKey": "key", "UpdateFunctionCode": "function", "PutBucketPolicy": "policy"}
    first = {"name": KEY, "kind": "key", "of": "nightly-print", "since": STOLEN, "until": ""}
    return [first] + [{"name": e["opens"], "kind": kinds[e["action"]], "of": e["target"], "since": e["time"], "until": e["until"]} for e in events if e["opens"] and e["result"] == "ok"]


if __name__ == "__main__":
    part = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    now = {1: "09:00", 2: "09:20", 3: "09:40"}[part]
    events = [event for n in range(1, part + 1) for event in read(f"events-{n}.csv")]
    mine = thiefs_events(events, KEY, STOLEN)
    doors = doors_of(mine)
    print(f"It is {now}. {len(mine)} of {len(events)} events go back to the stolen key.\n")
    print("Still open:")
    left = still_open(doors, read("steps.csv"), now)
    for door in left:
        print(f"  {door['name']:<22}{door['kind']:<10}since {door['since']}   ends {door['until'] or 'never'}")
    print("\nDo this, in this order:")
    for number, (do, what) in enumerate(plan(left), 1):
        print(f"  {number}. {do} {what}")
    print("\nWhat you may say:")
    for question in QUESTIONS:
        print(f"  {question['text']:<48}{answer(question, mine, LOGS)}")
