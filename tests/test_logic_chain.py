import copy
import json
import unittest

from scripts import validate_logic_chain as v


def load():
    return json.loads(v.PATH.read_text(encoding="utf-8"))


class LogicChainTests(unittest.TestCase):
    def test_committed_snapshot_is_valid(self):
        self.assertEqual(v.main(), 0)

    def test_every_prediction_attaches_to_a_chain_node(self):
        data = load()
        nodes = {n["id"] for n in data["nodes"]}
        for p in data["predictions"]:
            self.assertIn(p["from"], nodes)

    def test_unknown_edge_endpoint_is_rejected(self):
        data = copy.deepcopy(load())
        data["edges"][0]["to"] = "LC-99"
        self.assertTrue(v.check(data))

    def test_private_linear_link_is_rejected(self):
        data = copy.deepcopy(load())
        data["predictions"][0]["comparison"] = "https://linear.app/example/issue/TOR-1"
        self.assertTrue(v.check(data))

    def test_overclaim_is_rejected(self):
        data = copy.deepcopy(load())
        data["predictions"][0]["verdict"] = "Confirmed"
        self.assertTrue(v.check(data))

    def test_refuted_count_is_derived_not_stored(self):
        data = load()
        self.assertNotIn("refuted_count", data)
        self.assertTrue(all(p["status"] in v.PRED_STATUS for p in data["predictions"]))


if __name__ == "__main__":
    unittest.main()
