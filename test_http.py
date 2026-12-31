"""Exercise the actual local HTTP handlers without touching the user's log."""
import json
import sqlite3
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import server


class SupportTest(unittest.TestCase):
    def test_session(self):
        http = server.HTTPServer(('127.0.0.1', 0), server.Handler)
        base = 'http://127.0.0.1:' + str(http.server_port)
        connect = sqlite3.connect
        ready = threading.Event()

        def serve():
            with patch.object(sqlite3, 'connect', lambda path: connect(
                    ':memory:' if path == 'activity.db' else path)):
                server.app = server.App(100000)
            ready.set()
            http.serve_forever()

        def post(path, **data):
            req = Request(base + path, json.dumps(data).encode(),
                          {'Content-Type': 'application/json'})
            with urlopen(req, timeout=60) as res:
                return json.load(res)

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        self.assertTrue(ready.wait(120))
        try:
            with urlopen(base + '/') as res:
                self.assertIn(b'CloudMind', res.read())
            self.assertEqual(len(post('/init')['meta']['hotel_name']), 50)
            chat = post('/chat', q='Comment filtrer les avis ?', mode='rerank', use=False)
            self.assertEqual(chat['hits'][0]['review_id'], 'CM1')
            post('/vote', id=chat['id'], vote=1)
            self.assertEqual(post('/stats')['usage'][3], 1)
            refusal = post('/chat', q='Refund policy?', mode='semantic', use=False)
            self.assertTrue(refusal['escalate'])
            with self.assertRaises(HTTPError):
                post('/stats', filters={'invalid': 'x'})
        finally:
            http.shutdown()
            thread.join()
            http.server_close()


if __name__ == '__main__':
    unittest.main()

