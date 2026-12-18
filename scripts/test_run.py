"""Offline checks for the phase-0 guardrails. Run after scripts/phase0.py."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import phase0 as run


class Preflight(unittest.TestCase):
    def test_probe(self):
        self.assertEqual(run.check_glb(run.PROBE), run.check_glb(run.BUILD / 'probe-dist/__probe__/probe.glb'))

    def test_reject_bad_model(self):
        original = run.PROBE.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'invalid.glb'
            for invalid in [original[:-1], original.replace(b'evidence_id', b'evidence_xx'),
                            original.replace(b'evidence_level', b'evidence_other')]:
                target.write_bytes(invalid)
                with self.assertRaises(ValueError):
                    run.check_glb(target)

    def test_reject_unlicensed_source_and_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'data'
            data.mkdir()
            item = dict(id='TEST', title='', type='photo', creator='', date_created='',
                        holding_institution='', url='', retrieved_at='', license='unknown',
                        usable_in_product=False, local_path='', evidence_level='D', notes='')
            with patch.object(run, 'ROOT', data.parent):
                sources = data / 'sources.jsonl'
                for bad in [dict(item, license=''), dict(item, usable_in_product=True),
                            dict(item, local_path='fake.jpg'), dict(item, evidence_level='X')]:
                    sources.write_text(json.dumps(bad))
                    with self.assertRaises(ValueError):
                        run.check_input()
                sources.write_text((json.dumps(item) + '\n') * 2)
                with self.assertRaises(ValueError):
                    run.check_input()


if __name__ == '__main__':
    unittest.main()
