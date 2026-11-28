"""Local-only HTTP, SQLite and installation integration checks."""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'skills/data-path-doctor/scripts'
sys.path.insert(0, str(SCRIPTS))
from api_inspect import inspect_url
from utilities import iter_project_files


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json' if self.path == '/json' else 'text/plain')
        self.end_headers()
        self.wfile.write(b'{"symbol":"DEMO","price":42,"token":"synthetic-private-value"}'
                         if self.path == '/json' else b'synthetic-private-value')

    def log_message(self, *args):
        pass


class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_local_http_structure_without_values(self):
        result = inspect_url('http://127.0.0.1:%s/json' % self.server.server_port,
                             2, ['symbol', 'price'], False)
        self.assertEqual(result['status'], 200)
        self.assertTrue(result['contract_match'])
        self.assertNotIn('synthetic-private-value', json.dumps(result))
        self.assertNotIn('DEMO', json.dumps(result))

    def test_plain_body_is_withheld(self):
        result = inspect_url('http://127.0.0.1:%s/plain' % self.server.server_port, 2, [], False)
        self.assertFalse(result['json_valid'])
        self.assertNotIn('synthetic-private-value', json.dumps(result))

    def test_url_credentials_are_not_echoed(self):
        result = inspect_url('https://user:synthetic-private-value@example.com/?q=private', 1, [], False)
        self.assertNotIn('synthetic-private-value', json.dumps(result))
        self.assertNotIn('q=private', json.dumps(result))

    def test_sqlite_wrong_filter_reproduced_without_fixture_writes(self):
        conn = sqlite3.connect(':memory:')
        try:
            conn.executescript((ROOT / 'tests/fixtures/empty-database/schema.sql').read_text())
            conn.execute('PRAGMA query_only=ON')
            self.assertEqual(conn.execute("SELECT * FROM stocks WHERE status='ACTIVE'").fetchall(), [])
            self.assertEqual(len(conn.execute("SELECT * FROM stocks WHERE status='active'").fetchall()), 1)
        finally:
            conn.close()

    @unittest.skipUnless(hasattr(os, 'symlink'), 'requires symlinks')
    def test_scan_does_not_follow_external_file_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'app'
            root.mkdir()
            outside = Path(td) / 'private.py'
            outside.write_text('private')
            (root / 'link.py').symlink_to(outside)
            self.assertEqual(list(iter_project_files(root)), [])

    @unittest.skipUnless(shutil.which('bash'), 'requires bash')
    def test_installer_copies_and_refuses_existing_destination(self):
        with tempfile.TemporaryDirectory() as td:
            command = ['bash', str(ROOT / 'install.sh'), 'project']
            first = subprocess.run(command, cwd=td, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            dest = Path(td) / '.claude/skills/data-path-doctor'
            source = ROOT / 'skills/data-path-doctor'
            for p in source.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts:
                    self.assertEqual(p.read_bytes(), (dest / p.relative_to(source)).read_bytes())
            (dest / 'keep.txt').write_text('user work')
            again = subprocess.run(command, cwd=td, capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual((dest / 'keep.txt').read_text(), 'user work')
