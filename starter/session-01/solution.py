"""Session 1 drill: what could that key reach?

account.json  users, roles and functions of one AWS account, with their rules
calls.csv     one month of normal work: who, action, resource, times

The key of the user nightly-print was stolen. The user can do very little. But it may borrow roles, and a role may
have more rights. Follow the key from role to role. Then change one rule, so that the way is closed and the normal
work still runs.

The account is constructed, and the rules are simpler than in AWS: no conditions, no session policies, one account.
"trust" lists who may borrow the role: one user, the whole account (it ends in ":root"), or an AWS service.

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
ROOT = "arn:aws:iam::111122223333:root"   # in a trust rule, this means the whole account


def matches(pattern: str | list[str], text: str) -> bool:
    """Given: does the text fit the pattern, or one pattern of a list? * stands for any text."""
    patterns = [pattern] if isinstance(pattern, str) else pattern
    return any(re.fullmatch(re.escape(p).replace(r"\*", ".*"), text) for p in patterns)


def decide(policy: list[dict], action: str, resource: str) -> str:
    """What does this policy say about the request: "Deny", "Allow" or "nothing"?

    Look only at the rules whose Action and Resource both match. One "Deny" is stronger than every "Allow".
    """
    effects = [rule["Effect"] for rule in policy if matches(rule["Action"], action) and matches(rule["Resource"], resource)]
    return "Deny" if "Deny" in effects else "Allow" if effects else "nothing"


def may(who: dict, action: str, resource: str) -> bool:
    """May this user or role do it? The policy must say "Allow". If there is a "boundary", it must say "Allow" too."""
    limits = [who["policy"]] + ([who["boundary"]] if "boundary" in who else [])
    return all(decide(policy, action, resource) == "Allow" for policy in limits)


def may_borrow(who: dict, role: dict) -> bool:
    """May `who` borrow this role? The action is "sts:AssumeRole", the resource is the ARN of the role.

    The role trusts this one user (who["arn"] is in role["trust"]): yes, unless the policy of `who` says "Deny".
    The role trusts the whole account (ROOT is in role["trust"]): only if `who` may do it.
    Otherwise: no.
    """
    if who["arn"] in role["trust"]:
        return decide(who["policy"], "sts:AssumeRole", role["arn"]) != "Deny"
    return ROOT in role["trust"] and may(who, "sts:AssumeRole", role["arn"])


def reach(account: dict, start: str) -> dict[str, list[str]]:
    """Everybody that `start` can become, with the shortest way: {"letters-reader": ["nightly-print", "letters-reader"]}

    The start is in it too, with the way [start]. doors(account, name) gives the next roles. Do not visit a role twice.
    """
    ways = {start: [start]}
    queue = [start]
    for name in queue:
        for role in doors(account, name):
            if role not in ways:
                ways[role] = ways[name] + [role]
                queue.append(role)
    return ways


def broken(account: dict, calls: list[dict]) -> list[dict]:
    """The calls of a normal month that this account would refuse.

    A call has "who", "action" and "resource". For "sts:AssumeRole", ask may_borrow. For all others, ask may.
    """
    people = everybody(account)
    roles = {role["arn"]: role for role in account["roles"].values()}

    def works(call: dict) -> bool:
        who = people[call["who"]]
        if call["action"] == "sts:AssumeRole":
            return may_borrow(who, roles[call["resource"]])
        return may(who, call["action"], call["resource"])
    return [call for call in calls if not works(call)]


# ---- given: the doors, the changes and the report ----
def everybody(account: dict) -> dict[str, dict]:
    """Users and roles together, by name."""
    return {**account["users"], **account["roles"]}


def doors(account: dict, name: str) -> list[str]:
    """The roles that are one step away from this user or role. There are two kinds of doors:

    1. Borrow a role.
    2. Change the code of a function. The new code then runs with the role of this function.
    """
    who = everybody(account)[name]
    borrowed = [role for role, rules in account["roles"].items() if may_borrow(who, rules)]
    changed = [f["role"] for f in account["functions"].values() if may(who, "lambda:UpdateFunctionCode", f["arn"])]
    return borrowed + changed


GOALS = [
    ("read the letters of patients", "s3:GetObject", "arn:aws:s3:::brackenhall-letters/2026-07/L-5120.pdf"),
    ("read the list of visits", "s3:GetObject", "arn:aws:s3:::brackenhall-visits/2026-07-20.csv"),
    ("delete a backup", "s3:DeleteObject", "arn:aws:s3:::brackenhall-backup/2026-07-05.zip"),
    ("make a new user with any rights", "iam:PutUserPolicy", "arn:aws:iam::111122223333:user/anybody"),
]
READER, RELEASE = "arn:aws:iam::111122223333:role/letters-reader", "arn:aws:iam::111122223333:user/release-bot"
CHANGES = [  # name, whose rule, which part, which rule, the new value (None: remove the rule)
    ("A  nightly-print may borrow no role", ("users", "nightly-print", "policy", 1), None),
    ("B  nightly-print may borrow only letters-reader", ("users", "nightly-print", "policy", 1, "Resource"), READER),
    ("C  letters-release may not change functions", ("roles", "letters-release", "policy", 0), None),
    ("D  letters-release trusts only release-bot", ("roles", "letters-release", "trust"), [RELEASE]),
    ("E  letters-reader reads only this month", ("roles", "letters-reader", "policy", 0, "Resource"),
     ["arn:aws:s3:::brackenhall-letters", "arn:aws:s3:::brackenhall-letters/2026-07/*"]),
]


def changed(account: dict, path: tuple, value) -> dict:
    """A copy of the account with one change."""
    new = copy.deepcopy(account)
    place = new
    for key in path[:-1]:
        place = place[key]
    if value is None:
        del place[path[-1]]
    else:
        place[path[-1]] = value
    return new


def way_to(account: dict, start: str, action: str, resource: str) -> list[str]:
    """The shortest way from the start to somebody who may do this, or an empty list."""
    people = everybody(account)
    return next((way for name, way in reach(account, start).items() if may(people[name], action, resource)), [])


if __name__ == "__main__":
    account = json.loads((HERE / "account.json").read_text())
    with (HERE / "calls.csv").open() as file:
        calls = list(csv.DictReader(file))
    start = "nightly-print"
    print(f"The key of {start} can become:")
    for name, way in reach(account, start).items():
        if name != start:
            print("  " + " > ".join(way))
    print("\nSo with this key, somebody can:")
    for goal, action, resource in GOALS:
        way = way_to(account, start, action, resource)
        print(f"  {goal:<33}{'yes, as ' + way[-1] if way else 'no way found'}")
    print(f"\n{'One change':<50}{'new user':<11}normal work")
    _, action, resource = GOALS[-1]
    for name, path, value in CHANGES:
        new = changed(account, path, value)
        lost = sum(int(call["times"]) for call in broken(new, calls))
        way = way_to(new, start, action, resource)
        print(f"{name:<50}{'open' if way else 'closed':<11}{f'refused calls: {lost}' if lost else 'runs'}")
