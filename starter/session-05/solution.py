"""Session 5 drill: test the limit before you switch it on.

org.json   the units and accounts of the organization. Each has a "parent". One account manages all the others
calls.csv  one month of normal work: account, who, action, region, times

Patient data should stay in Europe. A colleague has written a limit for all accounts: no work outside two regions.
Before you switch it on, play last month's calls against it. What would it stop?

The rules are simpler than in AWS: a limit has only "Deny" statements, and AWS's own FullAWSAccess is always there.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import copy
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def matches(pattern: str | list[str], text: str) -> bool:
    """Given: does the text fit the pattern, or one pattern of a list? * stands for any text."""
    patterns = [pattern] if isinstance(pattern, str) else pattern
    return any(re.fullmatch(re.escape(p).replace(r"\*", ".*"), text) for p in patterns)


def denies(rule: dict, call: dict) -> bool:
    """Does this "Deny" rule stop the call? All parts that the rule has must fit:

    Action       the action matches it
    NotAction    the action does NOT match it
    regions      the region of the call is NOT in this list
    except_who   call["who"] is NOT in this list
    """
    return (
        ("Action" not in rule or matches(rule["Action"], call["action"]))
        and ("NotAction" not in rule or not matches(rule["NotAction"], call["action"]))
        and ("regions" not in rule or call["region"] not in rule["regions"])
        and call["who"] not in rule.get("except_who", [])
    )


def limits_of(org: dict, account: str) -> list[dict]:
    """All limits for this account: the policies of its unit, of the unit above, and so on up to the top (parent None).

    The management account has no limits: AWS never applies them there.
    """
    if org["accounts"][account]["management"]:
        return []
    found, unit = [], org["accounts"][account]["parent"]
    while unit:
        found += org["units"][unit]["policies"]
        unit = org["units"][unit]["parent"]
    return found


def refused(org: dict, calls: list[dict]) -> list[dict]:
    """The calls that at least one limit of their account would stop."""
    return [call for call in calls if any(denies(rule, call) for rule in limits_of(org, call["account"]))]


def effect(org: dict, calls: list[dict]) -> dict[str, dict[str, int]]:
    """Who would notice? {account: {action: number of calls that are refused}}. Add up "times". Only accounts with refused calls."""
    found = {}
    for call in refused(org, calls):
        mine = found.setdefault(call["account"], {})
        mine[call["action"]] = mine.get(call["action"], 0) + int(call["times"])
    return found


def unprotected(org: dict, rule: dict) -> list[str]:
    """The accounts that this limit does not reach."""
    return [account for account in org["accounts"] if rule not in limits_of(org, account)]


# ---- given: the versions of the limit and the report ----
EUROPE = ["eu-west-1", "eu-central-1"]
GLOBAL = ["iam:*", "sts:*", "cloudfront:*", "route53:*", "support:*", "organizations:*"]
FIRST = {"Effect": "Deny", "Action": "*", "regions": EUROPE}
SECOND = {"Effect": "Deny", "NotAction": GLOBAL, "regions": EUROPE}
THIRD = {**SECOND, "except_who": ["dictation"]}


def attached(org: dict, unit: str, rule: dict) -> dict:
    """A copy of the organization with this limit on one unit."""
    new = copy.deepcopy(org)
    new["units"][unit]["policies"].append(rule)
    return new


if __name__ == "__main__":
    org = json.loads((HERE / "org.json").read_text())
    with (HERE / "calls.csv").open() as file:
        calls = list(csv.DictReader(file))
    for name, unit, rule in [
        ("1  nothing outside Europe, for the clinics", "Clinics", FIRST),
        ("2  the same, but global services may work", "Clinics", SECOND),
        ("3  the same, but dictation may work too", "Clinics", THIRD),
        ("4  limit 3, for the whole organization", "Root", THIRD),
    ]:
        new = attached(org, unit, rule)
        print(name)
        for account, actions in effect(new, calls).items():
            print(f"  {account:<16}{', '.join(f'{action} {n}' for action, n in actions.items())}")
        print(f"  not protected: {', '.join(unprotected(new, rule))}\n")
