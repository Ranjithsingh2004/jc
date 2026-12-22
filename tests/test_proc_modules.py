import os
import unittest
import json
from typing import Dict
import jc.parsers.proc_modules

THIS_DIR = os.path.dirname(os.path.abspath(__file__))


class MyTests(unittest.TestCase):
    f_in: Dict = {}
    f_json: Dict = {}

    @classmethod
    def setUpClass(cls):
        fixtures = {
            'proc_modules': (
                'fixtures/linux-proc/modules',
                'fixtures/linux-proc/modules.json')
        }

        for file, filepaths in fixtures.items():
            with open(os.path.join(THIS_DIR, filepaths[0]), 'r', encoding='utf-8') as a, \
                 open(os.path.join(THIS_DIR, filepaths[1]), 'r', encoding='utf-8') as b:
                cls.f_in[file] = a.read()
                cls.f_json[file] = json.loads(b.read())


    def test_proc_modules_nodata(self):
        """
        Test 'proc_modules' with no data
        """
        self.assertEqual(jc.parsers.proc_modules.parse('', quiet=True), [])

    def test_proc_modules(self):
        """
        Test '/proc/modules'
        """
        self.assertEqual(jc.parsers.proc_modules.parse(self.f_in['proc_modules'], quiet=True),
                                                       self.f_json['proc_modules'])

    def test_proc_modules_other_taint_flags(self):
        """
        Test '/proc/modules' with staging, live patch, loading, unloading, and unknown taint flags
        """
        data = '''snd_bcm2835 24576 1 - Live 0x0000000000000000 (C)
livepatch_fix 16384 1 - Live 0x0000000000000000 (OEK)
nvidia 62734336 0 - Loading 0x0000000000000000 (POE+)
dummy 16384 0 - Unloading 0x0000000000000000 (-)
newer 16384 0 - Live 0x0000000000000000 (J)
'''
        result = jc.parsers.proc_modules.parse(data, quiet=True)
        self.assertEqual(
            [(x['module'], x['status'], x['taint_state'], x['taint_state_verbose']) for x in result],
            [
                ('snd_bcm2835', 'Live', ['C'], ['Staging driver module loaded']),
                ('livepatch_fix', 'Live', ['O', 'E', 'K'], [
                    'Out-of-tree (externally built) module loaded',
                    'Unsigned module loaded',
                    'Live patch module loaded'
                ]),
                ('nvidia', 'Loading', ['P', 'O', 'E', '+'], [
                    'Proprietary or non-GPL-compatible module loaded',
                    'Out-of-tree (externally built) module loaded',
                    'Unsigned module loaded',
                    'Module is being loaded'
                ]),
                ('dummy', 'Unloading', ['-'], ['Module is being unloaded']),
                ('newer', 'Live', ['J'], ['Unknown taint flag: J'])
            ]
        )


if __name__ == '__main__':
    unittest.main()
