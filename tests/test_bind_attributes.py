import json
import unittest

from pubsublib.aws.utils.helper import bind_attributes


class TestBindAttributes(unittest.TestCase):
    def test_list_becomes_string_array_with_valid_json(self):
        bound = bind_attributes(
            {
                "source": "dokumentor",
                "contains": ["orderId", "orderFileId", "jobId"],
                "event_type": "report_rebranding.complete",
            }
        )
        self.assertEqual(
            bound["event_type"],
            {"DataType": "String", "StringValue": "report_rebranding.complete"},
        )
        self.assertEqual(bound["contains"]["DataType"], "String.Array")
        self.assertEqual(
            bound["contains"]["StringValue"],
            '["orderId","orderFileId","jobId"]',
        )
        json.loads(bound["contains"]["StringValue"])

    def test_list_is_not_python_repr(self):
        bound = bind_attributes({"contains": ["order", "request"]})
        self.assertNotEqual(bound["contains"]["StringValue"], str(["order", "request"]))
        self.assertNotIn("'", bound["contains"]["StringValue"])

    def test_string_list_json_stays_string(self):
        """Callers that already json.dumps(contains) keep String DataType."""
        value = json.dumps(["orderId", "jobId"])
        bound = bind_attributes({"contains": value})
        self.assertEqual(
            bound["contains"],
            {"DataType": "String", "StringValue": value},
        )

    def test_dict_becomes_string_map_with_valid_json(self):
        bound = bind_attributes({"meta": {"a": 1, "b": "x"}})
        self.assertEqual(bound["meta"]["DataType"], "String.Map")
        self.assertEqual(json.loads(bound["meta"]["StringValue"]), {"a": 1, "b": "x"})

    def test_bool_stays_number_like_before(self):
        # bool is a subclass of int; previous behaviour used Number + str(True).
        bound = bind_attributes({"flag": True})
        self.assertEqual(
            bound["flag"],
            {"DataType": "Number", "StringValue": "True"},
        )

    def test_number_and_bytes_unchanged(self):
        bound = bind_attributes({"partner_id": 0, "blob": b"abc"})
        self.assertEqual(
            bound["partner_id"],
            {"DataType": "Number", "StringValue": "0"},
        )
        self.assertEqual(
            bound["blob"],
            {"DataType": "Binary", "BinaryValue": b"abc"},
        )


if __name__ == "__main__":
    unittest.main()
