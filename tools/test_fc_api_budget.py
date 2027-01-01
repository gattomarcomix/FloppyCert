import os
import tempfile
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from types import SimpleNamespace
from fc_api_budget import observe, summarize

class BudgetTest(unittest.TestCase):
    def test_success_and_failure(self):
        with tempfile.TemporaryDirectory() as root:
            path = root + '/budget.jsonl'
            with patch.dict(os.environ, {'FC_API_BUDGET_FILE': path, 'GITHUB_TOKEN': 'secret'}):
                req = urllib.request.Request('https://api.github.com/repos/a/b?secret=hidden')
                with observe('test', req, 'secret') as record:
                    record(SimpleNamespace(code=200, headers={'X-RateLimit-Remaining': '42'}))
                with self.assertRaises(urllib.error.HTTPError):
                    with observe('test', req, 'secret'):
                        raise urllib.error.HTTPError(req.full_url, 403, 'denied', {}, None)
                with self.assertRaises(OSError):
                    with observe('test', req, 'secret'):
                        raise OSError('secret')
                result = summarize(path)['groups'][0]
                self.assertEqual((result['attempted'], result['completed'], result['errors']), (3, 2, 2))
                with open(path) as f:
                    self.assertNotIn('secret', f.read())

if __name__ == '__main__':
    unittest.main()
