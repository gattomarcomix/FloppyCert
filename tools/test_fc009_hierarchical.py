"""FC009 notification publication must fail closed on GitHub POST errors."""
import contextlib
import io
import unittest
from unittest.mock import patch

import fc009_hierarchical as fc009


class PublishBindingOrderTests(unittest.TestCase):
    def setUp(self):
        self.notifications = ["FC009 BINDING ORDER: plan/001-a-core certified baseline " + "a" * 40]

    def test_post_success_is_the_only_path_to_issued_status(self):
        output = io.StringIO()
        with patch.object(fc009, "api", return_value={"id": 123}) as api, contextlib.redirect_stdout(output):
            result = fc009.publish_binding_order(self.notifications, fc009.HUB, "token")
        self.assertTrue(result)
        api.assert_called_once()
        self.assertEqual(api.call_args.args[:3], (
            "POST", f"/repos/{fc009.HUB}/issues/1/comments", "token"
        ))
        self.assertIn("FC009_ISSUE_COMMENT_POSTED", output.getvalue())
        self.assertIn("FC009_STATUS=BINDING_ORDER_ISSUED", output.getvalue())

    def test_post_failure_never_reports_binding_order_issued(self):
        output = io.StringIO()
        with patch.object(fc009, "api", side_effect=RuntimeError("HTTP 403")) as api, contextlib.redirect_stdout(output):
            with self.assertRaisesRegex(RuntimeError, "FC009_ISSUE_COMMENT_FAILED"):
                fc009.publish_binding_order(self.notifications, fc009.HUB, "token")
        api.assert_called_once()
        self.assertIn("FC009_ISSUE_COMMENT_FAILED RuntimeError", output.getvalue())
        self.assertIn("FC009_STATUS=ISSUE_COMMENT_FAILED", output.getvalue())
        self.assertNotIn("FC009_STATUS=BINDING_ORDER_ISSUED", output.getvalue())

    def test_empty_notifications_do_not_claim_an_order_was_issued(self):
        output = io.StringIO()
        with patch.object(fc009, "api") as api, contextlib.redirect_stdout(output):
            result = fc009.publish_binding_order([], fc009.HUB, "token")
        self.assertFalse(result)
        api.assert_not_called()
        self.assertIn("FC009_STATUS=NO_BINDING_ORDER_REQUIRED", output.getvalue())
        self.assertNotIn("FC009_STATUS=BINDING_ORDER_ISSUED", output.getvalue())

    def test_invalid_destination_fails_closed(self):
        output = io.StringIO()
        with patch.object(fc009, "api") as api, contextlib.redirect_stdout(output):
            with self.assertRaisesRegex(RuntimeError, "BLOCKED_INVALID_DEST"):
                fc009.publish_binding_order(self.notifications, "invalid/repo", "token")
        api.assert_not_called()
        self.assertIn("FC009_STATUS=BLOCKED_INVALID_DEST", output.getvalue())
        self.assertNotIn("FC009_STATUS=BINDING_ORDER_ISSUED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
