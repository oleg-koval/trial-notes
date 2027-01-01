import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Trials(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def cli(self, action, data=None, project='one', code=0):
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('trial-notes')), action, project],
                                input=json.dumps(data), text=True, capture_output=True,
                                env=dict(os.environ, HOME=self.home))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn('PRIVATE', result.stdout + result.stderr)
        return json.loads(result.stdout) if not code else None

    def test_isolation(self):
        row = dict(alias='t01',stage='setup',friction='PRIVATE')
        self.assertEqual(self.cli('put',row)['setup'],1)
        self.assertEqual(self.cli('summary',project='two')['setup'],0)
        self.cli('put',row,project='../two',code=2)
        self.cli('put',dict(row,stage='confirmed'),code=2)
        self.assertEqual(self.cli('summary')['confirmed'],0)

    def test_repeat(self):
        row = dict(alias='t01',stage='confirmed',own_repo=True,independent=True,task='PRIVATE',result='failed')
        self.cli('put',row)
        result = self.cli('put',dict(row,stage='repeat',second_task='another bug'))
        self.assertEqual((result['confirmed'],result['repeat']),(1,1))
