import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def event(who, login, action, address="home", result="ok", gives=""):
    return {"time": "2026-07-20 02:00", "who": who, "login": login, "action": action, "target": "", "address": address, "result": result, "gives": gives}


class WhatIsNormal(unittest.TestCase):
    def test_habits_of_each_one(self):
        past = [event("a", "K1", "Read"), event("a", "K1", "Write", "office"), event("b", "K2", "Read")]
        self.assertEqual(drill.habits(past), {"a": {"address": {"home", "office"}, "action": {"Read", "Write"}}, "b": {"address": {"home"}, "action": {"Read"}}})

    def test_signs_of_one_event(self):
        normal = {"a": {"address": {"home"}, "action": {"Read"}}}
        self.assertEqual(drill.signs(event("a", "K1", "Read"), normal), set())
        self.assertEqual(drill.signs(event("a", "K1", "Write", "far"), normal), {"new address", "new action"})
        self.assertEqual(drill.signs(event("a", "K1", "Read", result="denied"), normal), {"denied"})
        self.assertEqual(drill.signs(event("a", "K1", "Read", result="exists"), normal), set())

    def test_for_a_stranger_everything_is_new(self):
        self.assertEqual(drill.signs(event("z", "K9", "Read"), {}), {"new address", "new action"})


class FollowTheLogin(unittest.TestCase):
    events = [event("a", "K1", "AssumeRole", gives="L1"), event("role", "L1", "AssumeRole", gives="L2"), event("b", "K2", "AssumeRole", gives="L3")]

    def test_back_to_the_first_login(self):
        self.assertEqual([drill.origin(login, self.events) for login in ("L2", "L1", "K1", "L3", "K7")], ["K1", "K1", "K1", "K2", "K7"])


class Visitors(unittest.TestCase):
    def test_signs_of_one_visitor_are_added_up(self):
        normal = {"a": {"address": {"home"}, "action": {"AssumeRole"}}, "role": {"address": {"home"}, "action": {"Read"}}}
        events = [event("a", "K1", "AssumeRole", "far", gives="L1"), event("role", "L1", "Read", "far", "denied"), event("a", "K1", "Read")]
        self.assertEqual(drill.suspects(events, normal), {("K1", "far"): {"new address", "denied"}})
        self.assertEqual(set(drill.suspects(events, normal, 1)), {("K1", "far"), ("K1", "home")})

    def test_the_same_sign_twice_counts_once(self):
        normal = {"a": {"address": {"home"}, "action": {"Read"}}}
        self.assertEqual(drill.suspects([event("a", "K1", "Read", result="denied")] * 5, normal), {})


class WhatTheLogCannotSay(unittest.TestCase):
    def test_a_log_that_was_off(self):
        questions = [{"text": "one", "log": "x"}, {"text": "two", "log": "y"}, {"text": "three", "log": "x"}]
        self.assertEqual(drill.blind(questions, {"x"}), ["two"])
        self.assertEqual(drill.blind(questions, set()), ["one", "two", "three"])


if __name__ == "__main__":
    unittest.main()
