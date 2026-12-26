import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def event(time, login, action, result="ok", opens="", target=""):
    return {"time": time, "who": "x", "login": login, "action": action, "target": target, "address": "far", "result": result, "opens": opens, "until": ""}


def door(name, kind, of="", since="02:00", until=""):
    return {"name": name, "kind": kind, "of": of, "since": since, "until": until}


def step(time, do, what):
    return {"time": time, "do": do, "what": what}


class FollowTheThief(unittest.TestCase):
    def test_everything_that_goes_back_to_the_key(self):
        events = [event("01:00", "K", "AssumeRole", opens="OLD"), event("01:30", "OLD", "Read"), event("02:10", "K", "AssumeRole", opens="L1"), event("02:12", "OTHER", "Read"),
                  event("02:20", "L1", "UpdateFunctionCode", opens="function"), event("02:35", "function", "CreateAccessKey", opens="K2"), event("03:00", "K2", "Read")]
        self.assertEqual(drill.thiefs_events(events, "K", "02:10"), [events[2], *events[4:]])

    def test_only_what_really_opened_and_only_afterwards(self):
        events = [event("02:15", "function", "Read"), event("02:20", "K", "AssumeRole", "denied", "L1"), event("02:21", "L1", "Read"),
                  event("02:30", "K", "UpdateFunctionCode", opens="function"), event("03:15", "function", "Read")]
        self.assertEqual(drill.thiefs_events(events, "K", "02:10"), [events[1], events[3], events[4]])


class CloseTheDoors(unittest.TestCase):
    def test_which_step_closes_which_door(self):
        self.assertTrue(drill.closed_by(door("K", "key", "printer"), step("09:00", "switch off", "K")))
        self.assertFalse(drill.closed_by(door("K", "key", "printer"), step("09:00", "restore", "K")))
        self.assertTrue(drill.closed_by(door("f", "function"), step("09:00", "restore", "f")))
        self.assertFalse(drill.closed_by(door("f", "function"), step("09:00", "restore", "box")))
        self.assertTrue(drill.closed_by(door("box", "policy", "box"), step("09:00", "restore", "box")))
        self.assertTrue(drill.closed_by(door("L", "login", "reader"), step("09:00", "revoke", "reader")))
        self.assertFalse(drill.closed_by(door("L", "login", "reader"), step("09:00", "revoke", "other")))

    def test_a_door_that_opened_later_stays_open(self):
        self.assertFalse(drill.closed_by(door("L", "login", "reader", "09:01"), step("09:00", "revoke", "reader")))
        self.assertFalse(drill.closed_by(door("L", "login", "reader", "09:00"), step("09:00", "revoke", "reader")))
        self.assertTrue(drill.closed_by(door("K2", "key", "ann", "08:00"), step("09:00", "delete", "ann")))
        self.assertFalse(drill.closed_by(door("K3", "key", "ann", "09:35"), step("09:00", "delete", "ann")))

    def test_what_is_open_now(self):
        doors = [door("K", "key", "printer"), door("L", "login", "reader", until="14:25"), door("M", "login", "release", until="03:27")]
        steps = [step("09:00", "switch off", "K"), step("09:30", "revoke", "reader")]
        names = lambda now: [d["name"] for d in drill.still_open(doors, steps, now)]
        self.assertEqual([names(now) for now in ("03:00", "03:27", "09:00", "09:30")], [["K", "L", "M"], ["K", "L"], ["L"], []])
        self.assertEqual([d["name"] for d in drill.still_open(doors, [], "14:25")], ["K"])


class ThePlan(unittest.TestCase):
    def test_the_order_and_no_step_twice(self):
        doors = [door("K9", "key", "print-backup", "09:14"), door("f", "function", "f", "02:31"), door("K", "key", "printer", "02:10"), door("K8", "key", "print-backup", "02:35"),
                 door("L", "login", "reader", "02:25"), door("box", "policy", "box", "03:24")]
        self.assertEqual(drill.plan(doors), [("switch off", "K"), ("revoke", "reader"), ("restore", "f"), ("delete", "print-backup"), ("restore", "box")])


class WhatYouMaySay(unittest.TestCase):
    def test_no_line_is_not_the_same_as_no(self):
        events = [event("02:00", "K", "CreateUser"), event("02:01", "K", "StopLogging", "denied")]
        ask = lambda action, log: drill.answer({"action": action, "log": log}, events, {"calls"})
        self.assertEqual([ask("CreateUser", "calls"), ask("StopLogging", "calls"), ask("GetObject", "files")], ["yes", "no sign of it", "we cannot know"])


if __name__ == "__main__":
    unittest.main()
