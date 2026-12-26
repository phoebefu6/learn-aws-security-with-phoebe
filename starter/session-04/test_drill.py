import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def attempt(second, address="1", name="a", cookie="c", right="no", really="staff"):
    return {"time": f"08:{second // 60:02d}:{second % 60:02d}", "address": address, "name": name, "cookie": cookie, "right": right, "really": really}


def rule(limit, *parts, only_wrong=False):
    return {"parts": list(parts), "limit": limit, "only_wrong": only_wrong}


class Counting(unittest.TestCase):
    def test_the_key_of_a_rule(self):
        event = attempt(0, "1.2.3.4", "ann", "")
        self.assertEqual(drill.key_of(event, ["address"]), ("1.2.3.4",))
        self.assertEqual(drill.key_of(event, ["address", "name"]), ("1.2.3.4", "ann"))
        self.assertIsNone(drill.key_of(event, ["address", "cookie"]))

    def test_only_the_last_minutes(self):
        self.assertEqual(drill.recent([100, 700, 701, 1000], 1000), 2)
        self.assertEqual(drill.recent([100, 700, 701, 1000], 1000, 60), 1)
        self.assertEqual(drill.recent([], 1000), 0)


class TheRule(unittest.TestCase):
    def test_stop_after_the_limit(self):
        events = [attempt(i) for i in range(5)] + [attempt(5, "2")]
        self.assertEqual(drill.stopped(events, rule(3, "address")), events[3:5])
        self.assertEqual(drill.stopped(events, rule(3, "address", "name")), events[3:5])

    def test_stopped_attempts_count_and_empty_keys_do_not(self):
        events = [attempt(0), attempt(1), attempt(200), attempt(310), attempt(450)]
        self.assertEqual(drill.stopped(events, rule(2, "address")), [events[2], events[4]])
        self.assertEqual(drill.stopped([attempt(i, cookie="") for i in range(9)], rule(2, "cookie")), [])

    def test_count_only_wrong_passwords(self):
        events = [attempt(0, right="yes"), attempt(1), attempt(2, right="yes"), attempt(3), attempt(4, right="yes"), attempt(5), attempt(302)]
        self.assertEqual(drill.stopped(events, rule(2, "address", only_wrong=True)), events[4:6])


class WasItGood(unittest.TestCase):
    def test_thief_and_people(self):
        events = [attempt(0, really="thief"), attempt(1, right="yes", really="thief"), attempt(2, name="ann"), attempt(3, name="ann"), attempt(4, name="bob", really="patient")]
        self.assertEqual(drill.result(events, []), {"guesses": 2, "inside": True, "people": 0})
        self.assertEqual(drill.result(events, events[1:]), {"guesses": 1, "inside": False, "people": 2})

    def test_the_best_rule(self):
        r = lambda guesses, inside, people: {"guesses": guesses, "inside": inside, "people": people}
        self.assertEqual(drill.best({"a": r(1, False, 3), "b": r(5, True, 0), "c": r(40, False, 0), "d": r(20, False, 0)}), "d")
        self.assertIsNone(drill.best({"a": r(1, False, 3), "b": r(5, True, 0)}))


if __name__ == "__main__":
    unittest.main()
