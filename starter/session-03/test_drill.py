import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
ROOT = "arn:aws:iam::111122223333:root"


def person(name, *rules):
    return {"arn": f"arn:aws:iam::111122223333:role/{name}", "policy": [{"Effect": e, "Action": a, "Resource": "*"} for e, a in rules]}


def key(*rules, state="Enabled", gone_on=""):
    return {"arn": "arn:key/1", "state": state, "gone_on": gone_on, "policy": [{"Effect": e, "Principal": [p if p == ROOT else person(p)["arn"]], "Action": a} for e, p, a in rules]}


READ, OPEN = ("Allow", "s3:GetObject"), ("Allow", "kms:Decrypt")
FILE = {"file": "letter", "arn": "arn:aws:s3:::box/1.pdf", "key": "k"}


class TheKeyRule(unittest.TestCase):
    def test_by_name_or_through_the_account(self):
        named = key(("Allow", "a", "kms:Decrypt"))
        self.assertTrue(drill.key_allows(named, person("a"), "kms:Decrypt"))
        self.assertFalse(drill.key_allows(named, person("a"), "kms:PutKeyPolicy"))
        self.assertFalse(drill.key_allows(named, person("b", ("Allow", "*")), "kms:Decrypt"))
        account = key(("Allow", ROOT, "kms:*"))
        self.assertTrue(drill.key_allows(account, person("b", OPEN), "kms:Decrypt"))
        self.assertFalse(drill.key_allows(account, person("b"), "kms:Decrypt"))
        other = {**person("b"), "policy": [{"Effect": "Allow", "Action": "kms:Decrypt", "Resource": "arn:key/2"}]}
        self.assertFalse(drill.key_allows(account, other, "kms:Decrypt"))
        self.assertTrue(drill.key_allows(account, {**other, "policy": [{**other["policy"][0], "Resource": "arn:key/1"}]}, "kms:Decrypt"))

    def test_deny_wins_on_both_sides(self):
        account = key(("Allow", ROOT, "kms:*"), ("Deny", "a", "kms:Decrypt"))
        self.assertFalse(drill.key_allows(account, person("a", OPEN), "kms:Decrypt"))
        self.assertTrue(drill.key_allows(account, person("b", OPEN), "kms:Decrypt"))
        self.assertFalse(drill.key_allows(key(("Allow", "a", "kms:*")), person("a", ("Deny", "kms:Decrypt")), "kms:Decrypt"))
        self.assertFalse(drill.key_allows(key(("Allow", "a", "kms:*"), ("Deny", ROOT, "kms:Decrypt")), person("a"), "kms:Decrypt"))


class BothLocks(unittest.TestCase):
    def test_one_lock_is_not_enough(self):
        keys = {"k": key(("Allow", "a", "kms:Decrypt"))}
        self.assertTrue(drill.can_open(person("a", READ), FILE, keys))
        self.assertFalse(drill.can_open(person("a"), FILE, keys))
        self.assertFalse(drill.can_open(person("b", READ), FILE, keys))

    def test_no_key_and_a_key_that_is_off(self):
        self.assertTrue(drill.can_open(person("b", READ), {**FILE, "key": ""}, {}))
        for state in ("Disabled", "PendingDeletion"):
            self.assertFalse(drill.can_open(person("a", READ), FILE, {"k": key(("Allow", "a", "kms:*"), state=state)}))

    def test_all_readers_of_all_files(self):
        people = {"a": person("a", READ), "b": person("b", READ, OPEN), "c": person("c", OPEN)}
        files = [FILE, {**FILE, "file": "poster", "key": ""}]
        self.assertEqual(drill.readers(files, people, {"k": key(("Allow", ROOT, "kms:*"))}), {"letter": ["b"], "poster": ["a", "b"]})


class TheKeyItself(unittest.TestCase):
    def test_lost_only_when_the_key_is_gone(self):
        keys = {"k": key(state="PendingDeletion", gone_on="2026-09-21"), "off": key(state="Disabled")}
        files = [FILE, {**FILE, "file": "old", "key": "off"}, {**FILE, "file": "open", "key": ""}]
        self.assertEqual(drill.lost(files, keys, "2026-09-20"), [])
        self.assertEqual(drill.lost(files, keys, "2026-09-21"), ["letter"])

    def test_who_may_change_or_delete_the_key(self):
        people = {"a": person("a"), "b": person("b", ("Allow", "*")), "c": person("c")}
        k = key(("Allow", "a", "kms:Decrypt"), ("Allow", "c", "kms:ScheduleKeyDeletion"))
        self.assertEqual(drill.keepers(k, people), ["c"])
        self.assertEqual(drill.keepers(key(("Allow", "a", "kms:PutKeyPolicy")), people), ["a"])
        self.assertEqual(drill.keepers(key(("Allow", ROOT, "kms:*")), people), ["b"])


if __name__ == "__main__":
    unittest.main()
