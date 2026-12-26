"""Session 2 drill: would you have noticed?

past.csv   two weeks of normal work
night.csv  the night when the key was stolen, 19 July 20:00 to 20 July 09:00

Each line is one call, as CloudTrail keeps it, but shorter:
    who      the user or role          login    the access key that was used. AKIA stays, ASIA is borrowed
    action   what was asked            target   what it was about
    address  from which computer       result   "ok", "denied", or "exists" (there is one already)
    gives    the new login or key that AWS gave back, or empty

Learn what is normal. Find the visitors that do not belong there. Then say what this log cannot tell you.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example, and all events are invented.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).parent


def habits(events: list[dict]) -> dict[str, dict[str, set]]:
    """What is normal for each user or role? {who: {"address": {all addresses}, "action": {all actions}}}"""
    normal = {}
    for event in events:
        mine = normal.setdefault(event["who"], {"address": set(), "action": set()})
        mine["address"].add(event["address"])
        mine["action"].add(event["action"])
    return normal


def signs(event: dict, normal: dict) -> set[str]:
    """What is strange about this event? A set with some of: "new address", "new action", "denied".

    New means: this user or role never had it before. For somebody who is not in `normal`, everything is new.
    """
    mine = normal.get(event["who"], {"address": set(), "action": set()})
    found = {f"new {part}" for part in ("address", "action") if event[part] not in mine[part]}
    return found | ({"denied"} if event["result"] == "denied" else set())


def origin(login: str, events: list[dict]) -> str:
    """Which login was the first one? Follow it back: which event gave this login, and which login did that event use?

    Go back until no event gave the login. A login that nobody gave is its own origin.
    """
    givers = {event["gives"]: event["login"] for event in events if event["gives"]}
    while login in givers:
        login = givers[login]
    return login


def suspects(events: list[dict], normal: dict, least: int = 2) -> dict[tuple[str, str], set[str]]:
    """The visitors with at least `least` different signs: {(origin of the login, address): signs}

    One visitor is one origin at one address. Collect the signs of all its events.
    """
    found = {}
    for event in events:
        found.setdefault((origin(event["login"], events), event["address"]), set()).update(signs(event, normal))
    return {visitor: strange for visitor, strange in found.items() if len(strange) >= least}


def blind(questions: list[dict], switched_on: set[str]) -> list[str]:
    """The questions that nobody can answer, because the log was off. A question has "text" and "log"."""
    return [question["text"] for question in questions if question["log"] not in switched_on]


# ---- given: the questions and the report ----
QUESTIONS = [
    {"text": "Which roles did the key borrow?", "log": "management events"},
    {"text": "Which letters did somebody open?", "log": "file events"},
    {"text": "Who made the user print-backup?", "log": "management events"},
    {"text": "Which addresses did the server talk to?", "log": "flow logs"},
]
SWITCHED_ON = {"management events"}   # AWS keeps these for 90 days, also if you do nothing


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


if __name__ == "__main__":
    night, normal = read("night.csv"), habits(read("past.csv"))
    print(f"{len(night)} events in this night")
    for least in (1, 2, 3):
        found = suspects(night, normal, least)
        print(f"\nvisitors with {least} or more signs: {len(found)}")
        for (login, address), strange in found.items():
            print(f"  {login:<14}{address:<15}{', '.join(sorted(strange))}")
    thief = max(suspects(night, normal).items(), key=lambda item: len(item[1]))[0]
    print(f"\nEverything from {thief[0]} at {thief[1]}:")
    for event in night:
        if (origin(event["login"], night), event["address"]) == thief:
            print(f"  {event['time'][11:]}  {event['who']:<16}{event['action']:<20}{event['target']:<20}{event['result']}")
    print("\nNo answer in this log:")
    for text in blind(QUESTIONS, SWITCHED_ON):
        print("  " + text)
