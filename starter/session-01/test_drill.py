import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))

ROOT = "arn:aws:iam::111122223333:root"
BORROW = "sts:AssumeRole"


def rule(effect, action, resource):
    return {"Effect": effect, "Action": action, "Resource": resource}


def person(name, *policy, **more):
    return {"arn": f"arn:aws:iam::111122223333:user/{name}", "policy": list(policy), **more}


def role(name, trust, *policy, **more):
    return {"arn": f"arn:aws:iam::111122223333:role/{name}", "trust": trust, "policy": list(policy), **more}


class OneRequest(unittest.TestCase):
    def test_deny_is_stronger_than_allow(self):
        policy = [rule("Deny", "s3:GetObject", "box/staff/*"), rule("Allow", ["s3:GetObject", "s3:ListBucket"], "box/*")]
        self.assertEqual(drill.decide(policy, "s3:GetObject", "box/1.pdf"), "Allow")
        self.assertEqual(drill.decide(policy, "s3:GetObject", "box/staff/1.pdf"), "Deny")
        self.assertEqual(drill.decide(policy[::-1], "s3:GetObject", "box/staff/1.pdf"), "Deny")
        self.assertEqual(drill.decide(policy, "s3:DeleteObject", "box/1.pdf"), "nothing")

    def test_a_boundary_is_a_second_yes(self):
        limited = person("test", rule("Allow", "*", "*"), boundary=[rule("Allow", "s3:*", "test/*")])
        self.assertTrue(drill.may(limited, "s3:GetObject", "test/1.pdf"))
        self.assertFalse(drill.may(limited, "s3:GetObject", "letters/1.pdf"))
        self.assertFalse(drill.may(person("empty", boundary=[rule("Allow", "*", "*")]), "s3:GetObject", "test/1.pdf"))


class BorrowARole(unittest.TestCase):
    def test_the_whole_account_is_trusted(self):
        reader = role("reader", [ROOT])
        self.assertTrue(drill.may_borrow(person("a", rule("Allow", BORROW, "*role/read*")), reader))
        self.assertFalse(drill.may_borrow(person("b"), reader))
        self.assertFalse(drill.may_borrow(person("c", rule("Allow", BORROW, "*")), role("other", ["arn:aws:iam::111122223333:user/d"])))

    def test_one_user_is_trusted_by_name(self):
        day = role("day", ["arn:aws:iam::111122223333:user/a"])
        self.assertTrue(drill.may_borrow(person("a"), day))
        self.assertFalse(drill.may_borrow(person("a", rule("Deny", BORROW, "*")), day))


class TheWholeWay(unittest.TestCase):
    def setUp(self):
        go = lambda name: rule("Allow", BORROW, f"arn:aws:iam::111122223333:role/{name}")
        self.account = {
            "users": {"key": person("key", go("one"), go("two")), "other": person("other")},
            "roles": {"one": role("one", [ROOT], go("two"), go("three")), "two": role("two", [ROOT], go("one")),
                      "three": role("three", [ROOT], rule("Allow", "lambda:UpdateFunctionCode", "f-1")), "last": role("last", ["lambda.amazonaws.com"])},
            "functions": {"f": {"arn": "f-1", "role": "last"}},
        }

    def test_follow_the_key_and_stop_in_a_circle(self):
        self.assertEqual(drill.reach(self.account, "other"), {"other": ["other"]})
        ways = drill.reach(self.account, "key")
        self.assertEqual(set(ways), {"key", "one", "two", "three", "last"})
        self.assertEqual(ways["last"], ["key", "one", "three", "last"])

    def test_the_shortest_way(self):
        self.assertEqual(drill.reach(self.account, "key")["two"], ["key", "two"])

    def test_which_normal_calls_would_be_refused(self):
        call = lambda who, action, resource: {"who": who, "action": action, "resource": resource, "times": "1"}
        good = [call("key", BORROW, "arn:aws:iam::111122223333:role/one"), call("three", "lambda:UpdateFunctionCode", "f-1")]
        self.account["roles"]["mine"] = role("mine", ["arn:aws:iam::111122223333:user/other"])
        good.append(call("other", BORROW, "arn:aws:iam::111122223333:role/mine"))
        bad = [call("other", BORROW, "arn:aws:iam::111122223333:role/one"), call("key", "lambda:UpdateFunctionCode", "f-1")]
        self.assertEqual(drill.broken(self.account, [good[0], bad[0], good[1], bad[1], good[2]]), bad)


if __name__ == "__main__":
    unittest.main()
