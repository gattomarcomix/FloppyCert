import unittest
from unittest.mock import Mock
from fc_federated_identity import HUB
from fc_federated_policy import read_pinned_policy
from test_fc_fenced_publication import FakeRepository


class PolicyTests(unittest.TestCase):
    def invoke(self, raw=b'{"contract":{},"binding":{}}', **overrides):
        repo = FakeRepository()
        repo.fence_raw = raw
        args = dict(expected_head=repo.head, policy_path="fence.json",
                    read=Mock(wraps=repo.read), read_blob=Mock(wraps=repo.read_blob))
        args.update(overrides)
        return read_pinned_policy(**args), args

    def test_exact_head_and_blob(self):
        result, args = self.invoke()
        self.assertEqual(result, dict(contract={}, binding={}))
        self.assertTrue(all(call.args[0] == HUB for call in args["read"].call_args_list))
        args["read_blob"].assert_called_once()
        self.assertEqual(args["read_blob"].call_args.args[0], HUB)

    def test_missing_or_stale(self):
        for overrides in (dict(expected_head="9"*40), dict(policy_path="absent.json")):
            result, args = self.invoke(**overrides)
            self.assertIsNone(result)
            args["read_blob"].assert_not_called()

    def test_invalid_json(self):
        for raw in (b"not json", b"[]", b"null", b"42", b'"text"',
                    b'{"a":1,"a":2}', b'{"a":{"b":1,"b":2}}',
                    b'{"a":NaN}', b'{"a":Infinity}', b'{"a":-Infinity}',
                    b'{"a":', b'\xff'):
            result, args = self.invoke(raw)
            self.assertIsNone(result)
            args["read_blob"].assert_called_once()

    def test_invalid_blob(self):
        for raw in (b"tampered", None, "text", bytearray(b"{}")):
            result, _ = self.invoke(read_blob=Mock(return_value=raw))
            self.assertIsNone(result)

    def test_transport_failure(self):
        for key in ("read", "read_blob"):
            for error in (OSError("transport"), RuntimeError("unavailable")):
                result, _ = self.invoke(**{key: Mock(side_effect=error)})
                self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
