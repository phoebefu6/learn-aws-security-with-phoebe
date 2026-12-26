"""Session 4 drill: stop the guesser, not the clinic.

logins.csv  all attempts to log in from 08:00 to 08:10
    time     08:02:14               address  the internet address
    name     the user name          cookie   a mark in the browser. Empty if there is none
    right    was the password right: "yes" or "no"
    really   "staff", "patient" or "thief". Your rule must not use it. It is only for the check at the end

The 60 people of the clinic Station View share one internet address. A thief tries passwords from another address.
A rule counts attempts with the same key, for example the same address, in the last 5 minutes. If the limit is reached,
it stops the next attempt.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).parent
WINDOW = 300   # seconds


def seconds(time: str) -> int:
    """Given: "08:02:14" as seconds since midnight."""
    hours, minutes, rest = time.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + int(rest)


def key_of(event: dict, parts: list[str]) -> tuple | None:
    """What does the rule count for this event? A tuple with the value of each part: ("203.0.113.77", "patient-007")

    If one of the parts is empty, the answer is None. AWS WAF does not count such a request, and does not stop it.
    """
    raise NotImplementedError


def recent(times: list[int], now: int, window: int = WINDOW) -> int:
    """How many of these times are in the last `window` seconds? With window 300 and now 1000: from 701 to 1000."""
    raise NotImplementedError


def stopped(events: list[dict], rule: dict) -> list[dict]:
    """Play the events in order. Which ones does the rule stop? A rule has "parts", "limit" and "only_wrong".

    For each event: if `limit` or more counted attempts with the same key are recent, stop it.
    Then count this event for the later ones. But if "only_wrong" is True, count it only if it was not stopped
    and the password was wrong: a stopped attempt never reaches the password check.
    """
    raise NotImplementedError


def result(events: list[dict], out: list[dict]) -> dict:
    """What did the rule do?

    guesses  attempts of the thief that were not stopped
    inside   True if one of these had the right password
    people   how many different names of staff and patients were stopped at least once
    """
    raise NotImplementedError


def best(results: dict[str, dict]) -> str | None:
    """The name of the best rule: it stops no people, and the thief does not get inside. Of these, the fewest guesses.

    If no rule is good enough, the answer is None.
    """
    raise NotImplementedError


# ---- given: the rules and the report ----
RULES = {
    "A  20 for each address": {"parts": ["address"], "limit": 20, "only_wrong": False},
    "B  100 for each address": {"parts": ["address"], "limit": 100, "only_wrong": False},
    "C  5 for each address and name": {"parts": ["address", "name"], "limit": 5, "only_wrong": False},
    "D  5 for each cookie": {"parts": ["cookie"], "limit": 5, "only_wrong": False},
    "E  10 wrong ones for each address": {"parts": ["address"], "limit": 10, "only_wrong": True},
}


if __name__ == "__main__":
    with (HERE / "logins.csv").open() as file:
        events = list(csv.DictReader(file))
    print(f"{len(events)} attempts in 10 minutes\n")
    print(f"{'rule':<36}{'guesses that got through':>26}{'thief inside':>15}{'people stopped':>17}")
    results = {}
    for name, rule in {"no rule": None, **RULES}.items():
        r = result(events, stopped(events, rule) if rule else [])
        results[name] = r
        print(f"{name:<36}{r['guesses']:>26}{'yes' if r['inside'] else 'no':>15}{r['people']:>17}")
    print("\nbest:", best(results) or "none of them")
