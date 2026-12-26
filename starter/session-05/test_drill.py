import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def call(account, action, region="eu-west-1", who="app", times="1"):
    return {"account": account, "who": who, "action": action, "region": region, "times": times}


NO_DELETE = {"Effect": "Deny", "Action": ["log:Stop*", "log:Delete"]}
EUROPE = {"Effect": "Deny", "NotAction": "iam:*", "regions": ["eu-west-1"], "except_who": ["voice"]}
ORG = {
    "units": {"Root": {"parent": None, "policies": [NO_DELETE]}, "Clinics": {"parent": "Root", "policies": [EUROPE]}, "Small": {"parent": "Clinics", "policies": []}},
    "accounts": {"boss": {"parent": "Root", "management": True}, "log": {"parent": "Root", "management": False}, "one": {"parent": "Clinics", "management": False}, "two": {"parent": "Small", "management": False}},
}


class OneRule(unittest.TestCase):
    def test_action(self):
        self.assertTrue(drill.denies(NO_DELETE, call("one", "log:StopLogging")))
        self.assertFalse(drill.denies(NO_DELETE, call("one", "log:Read")))

    def test_not_action_region_and_exception(self):
        self.assertTrue(drill.denies(EUROPE, call("one", "s3:GetObject", "us-east-1")))
        self.assertFalse(drill.denies(EUROPE, call("one", "s3:GetObject")))
        self.assertFalse(drill.denies(EUROPE, call("one", "iam:ListUsers", "us-east-1")))
        self.assertFalse(drill.denies(EUROPE, call("one", "s3:GetObject", "us-east-1", "voice")))


class TheTree(unittest.TestCase):
    def test_limits_come_from_every_level_above(self):
        names = lambda account: sorted("europe" if rule is EUROPE else "log" for rule in drill.limits_of(ORG, account))
        self.assertEqual([names(a) for a in ("two", "one", "log")], [["europe", "log"], ["europe", "log"], ["log"]])

    def test_the_management_account_has_none(self):
        self.assertEqual(drill.limits_of(ORG, "boss"), [])


class LastMonth(unittest.TestCase):
    calls = [call("two", "s3:GetObject", "us-east-1", times="20"), call("two", "s3:GetObject", "us-west-2", times="3"), call("log", "s3:GetObject", "us-east-1"),
             call("log", "log:Delete", times="2"), call("boss", "log:Delete"), call("one", "s3:GetObject")]

    def test_refused_calls(self):
        self.assertEqual(drill.refused(ORG, self.calls), [self.calls[0], self.calls[1], self.calls[3]])

    def test_add_up_the_effect(self):
        self.assertEqual(drill.effect(ORG, self.calls), {"two": {"s3:GetObject": 23}, "log": {"log:Delete": 2}})

    def test_who_is_not_protected(self):
        self.assertEqual(drill.unprotected(ORG, EUROPE), ["boss", "log"])
        self.assertEqual(drill.unprotected(ORG, NO_DELETE), ["boss"])


if __name__ == "__main__":
    unittest.main()
