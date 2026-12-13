"""Regression tests for prose-humanizer/scripts/check_prose.py (synthetic text only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'prose-humanizer' / 'scripts' / 'check_prose.py'
sys.path.insert(0, str(SCRIPT.parent))
import check_prose as cp  # noqa: E402


def ids(text, mode='md'):
    return {h['id'] for h in cp.Audit(text, mode).run().hits}


class AuditTests(unittest.TestCase):
    def test_contrast_frames(self):
        self.assertIn('A1-contrast', ids('制约填充精度的并不是算法本身，而是参考面板的规模。'))
        self.assertIn('A1-contrast', ids('The main limit is not just speed but memory use across the panel.'))

    def test_quoted_examples_are_exempt(self):
        text = '例如“这不是技术问题，而是管理问题”这类句子常被引用。'
        self.assertNotIn('A1-contrast', ids(text))
        self.assertNotIn('A1-contrast', ids('Avoid phrases such as "not just faster, but better" in abstracts.'))

    def test_cue_colon_and_legitimate_colon(self):
        self.assertIn('A2-cue-colon', ids('一句话结论：深度越低，误差越大。'))
        self.assertIn('A2-cue-colon', ids('The key insight is: errors concentrate in rare variants.'))
        self.assertNotIn('A2-cue-colon', ids('The model has two components: a copying process and an error model.'))

    def test_vague_attribution_with_citation_is_skipped(self):
        self.assertIn('C3-vague-attribution', ids('研究表明，深度对精度影响很大。'))
        self.assertNotIn('C3-vague-attribution', ids('研究表明，深度对精度影响很大（李等，2020）。'))

    def test_word_mode_reports_markdown_residue(self):
        text = '**目标：** 评估填充精度。\n\n- 指标一\n- 指标二\n'
        self.assertIn('D2-markdown-residue', ids(text, 'word'))
        self.assertNotIn('D2-markdown-residue', ids(text, 'md'))

    def test_additive_run(self):
        text = 'Moreover, the panel matters. Furthermore, depth matters. The design follows from both.'
        self.assertIn('B3-additive-run', ids(text))

    def test_code_and_math_are_masked(self):
        text = 'Run `delve --not-only x but y` and compute $a - b$ for each site.'
        found = ids(text)
        self.assertNotIn('C1-lexicon', found)
        self.assertNotIn('A1-contrast', found)


class CompareTests(unittest.TestCase):
    def run_compare(self, a, b, **kw):
        return cp.compare(a, b, **kw)

    def test_identity_passes(self):
        t = '在1×深度下一致率为0.962（95% CI：0.951–0.973）（李等，2020）。\n'
        self.assertTrue(self.run_compare(t, t)['passed'])

    def test_changed_number_fails(self):
        r = self.run_compare('The rate was 0.962 at 1×.\n', 'The rate was 0.96 at 1×.\n')
        self.assertFalse(r['passed'])
        self.assertIn('0.962', r['invariants']['numbers']['lost'])

    def test_number_after_chinese_character_is_counted(self):
        a = '比较了1×和2×两个深度。综合来看，2×更稳定。\n'
        b = '比较了1×和2×两个深度，综合来看2×更稳定。\n'
        self.assertTrue(self.run_compare(a, b, allow_structure=True)['invariants']['numbers']['ok'])

    def test_lost_file_name_fails(self):
        a = '我们先用校验脚本 check_vcf.py 剔除了缺失率高于10%的位点。\n'
        b = '我们先用校验脚本剔除了缺失率高于10%的位点。\n'
        r = self.run_compare(a, b, allow_structure=True)
        self.assertFalse(r['passed'])
        self.assertEqual(r['invariants']['identifiers']['lost'], {'check_vcf.py': 1})

    def test_identifiers_ignore_ratios_and_urls(self):
        a = 'Files in raw_data/ and see https://example.org/a_b.py; 20/60 samples, and/or input/output.\n'
        b = 'Files in raw_data/ and see https://example.org/a_b.py; 20/60 samples, and input/output.\n'
        self.assertTrue(self.run_compare(a, b)['invariants']['identifiers']['ok'])

    def test_lost_citation_fails(self):
        r = self.run_compare('Accuracy rose (Chen et al., 2021).\n', 'Accuracy rose.\n')
        self.assertFalse(r['passed'])

    def test_protected_term(self):
        r = self.run_compare('We used GLIMPSE2.\n', 'We used the tool.\n', protect=['GLIMPSE2'])
        self.assertFalse(r['passed'])

    def test_paragraph_count_and_allow_structure(self):
        a, b = 'One.\n\nTwo.\n', 'One. Two.\n'
        self.assertFalse(self.run_compare(a, b)['passed'])
        self.assertTrue(self.run_compare(a, b, allow_structure=True)['passed'])

    def test_word_mode_allows_markup_removal_only(self):
        a = 'Compare `GLIMPSE2` on my [page](https://example.org/x).\n'
        good = 'Compare GLIMPSE2 on my page (https://example.org/x).\n'
        bad = 'Compare the tool on my page.\n'
        self.assertFalse(self.run_compare(a, good)['passed'])
        self.assertTrue(self.run_compare(a, good, word=True, allow_structure=True)['passed'])
        self.assertFalse(self.run_compare(a, bad, word=True, allow_structure=True)['passed'])

    def test_strict_qualifiers(self):
        a, b = '差异可能不具有实际意义。\n', '差异不具有实际意义。\n'
        self.assertTrue(self.run_compare(a, b)['passed'])
        self.assertFalse(self.run_compare(a, b, strict=True)['passed'])


class CliTests(unittest.TestCase):
    def test_isolated_mode_prints_utf8_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.md', Path(d) / 'b.md'
            a.write_text('值得注意的是，并不是深度，而是面板决定精度。\n', encoding='utf-8')
            b.write_text('面板决定精度。\n', encoding='utf-8')
            audit = subprocess.run([sys.executable, '-I', str(SCRIPT), 'audit', str(a), '--json'],
                                   capture_output=True)
            self.assertEqual(audit.returncode, 0)
            data = json.loads(audit.stdout.decode('utf-8'))
            self.assertTrue(any(h['id'] == 'A1-contrast' for h in data['hits']))
            self.assertIn('并不是', audit.stdout.decode('utf-8'))
            same = subprocess.run([sys.executable, '-I', str(SCRIPT), 'compare', str(a), str(a)], capture_output=True)
            self.assertEqual(same.returncode, 0)


if __name__ == '__main__':
    unittest.main()
