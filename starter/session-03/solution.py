"""Session 3 drill: who can really open the letter?

rules.json  "people": roles with their policy. "keys": KMS keys with their own policy, their state and,
            if somebody has planned to delete the key, the day when it is gone ("gone_on")
files.csv   file, its ARN, and the key that locks it. Empty means: AWS locks it with a key of S3, and the file rule is enough

Two locks protect a file: the rule for the file and the rule for the key. Today is 14 September 2026.

The rules are simpler than in AWS: no conditions, no grants, one account.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
ROOT = "arn:aws:iam::111122223333:root"   # in a key policy, this means the whole account


def matches(pattern: str | list[str], text: str) -> bool:
    """Given: does the text fit the pattern, or one pattern of a list? * stands for any text."""
    patterns = [pattern] if isinstance(pattern, str) else pattern
    return any(re.fullmatch(re.escape(p).replace(r"\*", ".*"), text) for p in patterns)


def decide(policy: list[dict], action: str, resource: str) -> str:
    """Given, from session 1: "Deny", "Allow" or "nothing"."""
    effects = [rule["Effect"] for rule in policy if matches(rule["Action"], action) and matches(rule["Resource"], resource)]
    return "Deny" if "Deny" in effects else "Allow" if effects else "nothing"


def key_allows(key: dict, who: dict, action: str) -> bool:
    """Do the rules let `who` do this with the key? A rule of the key has "Effect", "Principal" (a list) and "Action".

    1. A "Deny" for this action, for `who` or for ROOT, in the key policy: no. A "Deny" in the policy of `who`: no.
    2. The key policy allows `who` by name (who["arn"] is in "Principal"): yes.
    3. The key policy allows ROOT: only if the policy of `who` says "Allow" for key["arn"].
    4. Otherwise: no. The policy of `who` alone is never enough.
    """
    rules = [rule for rule in key["policy"] if matches(rule["Action"], action)]
    named = {rule["Effect"] for rule in rules if who["arn"] in rule["Principal"]}
    account = {rule["Effect"] for rule in rules if ROOT in rule["Principal"]}
    own = decide(who["policy"], action, key["arn"])
    if "Deny" in named | account or own == "Deny":
        return False
    return "Allow" in named or ("Allow" in account and own == "Allow")


def can_open(who: dict, file: dict, keys: dict) -> bool:
    """Can `who` open this file today? Both locks must open:

    - the policy of `who` allows "s3:GetObject" for file["arn"]
    - if the file has a key: the key is "Enabled", and it allows "kms:Decrypt"
    """
    if decide(who["policy"], "s3:GetObject", file["arn"]) != "Allow":
        return False
    if not file["key"]:
        return True
    key = keys[file["key"]]
    return key["state"] == "Enabled" and key_allows(key, who, "kms:Decrypt")


def readers(files: list[dict], people: dict, keys: dict) -> dict[str, list[str]]:
    """For each file: the names of all who can open it. {file["file"]: [names]}"""
    return {file["file"]: [name for name, who in people.items() if can_open(who, file, keys)] for file in files}


def lost(files: list[dict], keys: dict, day: str) -> list[str]:
    """The files that nobody can ever open again from this day on: their key is gone on or before `day`.

    A key that is only "Disabled" can be switched on again, so its files are not lost.
    """
    gone = {name for name, key in keys.items() if key["gone_on"] and key["gone_on"] <= day}
    return [file["file"] for file in files if file["key"] in gone]


def keepers(key: dict, people: dict) -> list[str]:
    """Who may change the policy of the key ("kms:PutKeyPolicy") or plan to delete it ("kms:ScheduleKeyDeletion")?"""
    actions = ("kms:PutKeyPolicy", "kms:ScheduleKeyDeletion")
    return [name for name, who in people.items() if any(key_allows(key, who, action) for action in actions)]


# ---- given: the report ----
if __name__ == "__main__":
    rules = json.loads((HERE / "rules.json").read_text())
    people, keys = rules["people"], rules["keys"]
    with (HERE / "files.csv").open() as handle:
        files = list(csv.DictReader(handle))
    print(f"{'file':<16}{'only the file rule':<58}both locks")
    both = readers(files, people, keys)
    for file in files:
        first = [name for name, who in people.items() if decide(who["policy"], "s3:GetObject", file["arn"]) == "Allow"]
        print(f"{file['file']:<16}{', '.join(first):<58}{', '.join(both[file['file']]) or 'nobody'}")
    print(f"\n{'key':<14}{'state':<18}who may change or delete it")
    for name, key in keys.items():
        print(f"{name:<14}{key['state']:<18}{', '.join(keepers(key, people)) or 'nobody'}")
    for day in ("2026-09-14", "2026-09-21"):
        print(f"\nlost for ever on {day}: {', '.join(lost(files, keys, day)) or 'nothing'}", end="")
    print()
