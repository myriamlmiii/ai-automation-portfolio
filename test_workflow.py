import hashlib
import hmac
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError
from workflow import verify, retry, execute


class WorkflowTests(unittest.TestCase):
    def test_offline(self):
        for name in ("make","n8n","zapier"):
            self.assertEqual(execute(name)["status"],"awaiting_review")

    def test_signature(self):
        key = b"test-fixture-only"
        raw = b'{"event":1}'
        tag = hmac.new(key,b"100."+raw,hashlib.sha256).hexdigest()
        self.assertEqual(verify(raw,100,tag,key,101),{"event":1})
        for body, now in [(raw,401),(b"{}",101)]:
            with self.assertRaises(ValueError):
                verify(body,100,tag,key,now)

    def test_backoff(self):
        waits = []
        call = Mock(side_effect=[TimeoutError(),TimeoutError(),"ok"])
        self.assertEqual(retry(call, waits.append),"ok")
        self.assertEqual(waits,[1,2])

    def test_stop(self):
        call = Mock(side_effect=TimeoutError())
        with self.assertRaises(TimeoutError):
            retry(call,lambda _:None)
        self.assertEqual(call.call_count,3)

    def test_do_not_retry_bad_input(self):
        call = Mock(side_effect=HTTPError("https://example.org",400,"invalid",{},None))
        with self.assertRaises(HTTPError):
            retry(call,lambda _:None)
        self.assertEqual(call.call_count,1)
