"""Regression tests for false-green context checks, using disposable files."""
import tempfile
import unittest
from pathlib import Path
from context_os import ROOT, PLAN_SECTIONS, boundary_errors, check_document, drift, generate, metadata, validate


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def test_links_and_deleted_inline_path(self):
        self.put('target.md', '# Existing heading\n')
        page = self.put('page.md', '[ok](target.md#existing-heading)\n[bad](target.md#gone)\n[deleted](gone.md)\n`backend/deleted.py`\n```md\n[example](not-real.md)\n```\n')
        errors = check_document(self.root, page)
        self.assertEqual(len(errors), 3, errors)
        self.assertTrue(any('missing heading' in e for e in errors))
        self.assertFalse(any('not-real' in e for e in errors))

    def test_metadata_rejects_bad_date_duplicate_and_invalid_status(self):
        _, errors = metadata('---\nstatus: invented\nowner: unknown\nowner: duplicate\nlast_verified: yesterday\n---\n', 'x.md')
        self.assertEqual(len(errors), 3)
        self.assertTrue(metadata('---\nstatus: current\n', 'x.md')[1])
        self.assertTrue(metadata('---\nstatus:\nowner: unknown\napplies_to: docs\n---\n', 'x.md')[1])

    def test_duplicate_adrs_and_adapter_contract(self):
        self.put('docs/architecture/decisions/ADR-001-first.md', '# First\n')
        self.put('docs/architecture/decisions/ADR-001-second.md', '# Second\n')
        self.put('CLAUDE.md', '# Unrelated instructions\n')
        errors = validate(self.root)
        self.assertTrue(any('Duplicate ADR identifier' in e for e in errors))
        self.assertTrue(any('adapter must point' in e for e in errors))

    def test_plan_lifecycle_and_required_sections(self):
        page = self.put('docs/plans/completed/task.md', '---\nstatus: active\nowner: unknown\ncreated: 2026-10-15\nlast_updated: 2026-10-15\nrelated_areas:\n  - docs\n---\n' + '\n'.join('## '+s for s in PLAN_SECTIONS if s != 'Validation'))
        errors = check_document(self.root, page)
        self.assertTrue(any('status must be completed' in e for e in errors))
        self.assertTrue(any('missing plan section Validation' in e for e in errors))

    def test_deprecated_requires_replacement(self):
        page = self.put('old.md', '---\nstatus: deprecated\nowner: unknown\n---\n# Old\n')
        self.assertTrue(any('replacement' in e for e in check_document(self.root, page)))

    def test_browser_boundary_and_server_test_import(self):
        self.put('frontend/src/app.js', "import x from '../../backend/main';\nconst key = process.env.GROQ_API_KEY;\n")
        self.put('backend/app/main.py', 'from tests.helpers import fixture\n')
        self.assertEqual(len(boundary_errors(self.root)), 3)

    def test_generation_is_deterministic_and_detects_source_drift(self):
        # Copy only generator inputs, never dotenv/runtime data/application dependencies.
        files = list((ROOT / 'backend/app').glob('*.py')) + list((ROOT / 'frontend/src').glob('*.js'))
        files += [ROOT / p for p in ('frontend/playwright.config.js', 'frontend/package.json', 'backend/requirements.txt', 'backend/.env.example')]
        for path in files:
            self.put(path.relative_to(ROOT), path.read_text())
        first = generate(self.root)
        self.assertEqual(first, generate(self.root))
        self.assertIn('`/api/v1/voice/{vid}/launch-check`', first['docs/generated/api-reference.md'])
        self.assertIn('## orders', first['docs/generated/database-schema.md'])
        for name, content in first.items():
            self.put(name, content)
        self.assertEqual(drift(self.root), [])
        path = self.root / 'backend/app/main.py'
        path.write_text(path.read_text() + '\n# changed implementation\n')
        self.assertTrue(drift(self.root))
        self.assertFalse((self.root / 'backend/data').exists())


if __name__ == '__main__':
    unittest.main()
