import json
import unittest
from decimal import Decimal
from empkg.normalization import optional_text, parse_decimal, parse_read_count, parse_taxonomy


class NormalizationTests(unittest.TestCase):
    def test_missing_and_zero(self):
        for value in (None, '', ' NaN ', 'unknown', 'Missing: Not provided'):
            self.assertIsNone(parse_decimal(value))
        self.assertEqual(parse_decimal('0.0'), Decimal('0.0'))
        self.assertEqual(optional_text('Small lake biome'), 'Small lake biome')
        self.assertEqual(parse_decimal('-6.28'), Decimal('-6.28'))

    def test_invalid_decimal(self):
        for value in ('Infinity', '1,5', 'not numeric'):
            with self.assertRaises(ValueError):
                parse_decimal(value)

    def test_counts(self):
        self.assertEqual(parse_read_count(18.0), 18)
        for value in (0, -1, 1.5, 'NaN', 'Infinity'):
            with self.assertRaises(ValueError):
                parse_read_count(value)

    def test_gap(self):
        raw = ['k__Bacteria','p__Proteobacteria','c__Gammaproteobacteria','o__Alteromonadales','f__Alteromonadaceae','g__unclassified','s__Pseudomonadales']
        parsed = parse_taxonomy(raw)
        self.assertEqual(len(parsed.path), 5)
        self.assertEqual(parsed.discarded, ((6, 'Pseudomonadales'),))
        self.assertEqual(json.loads(parsed.raw_json), raw)

    def test_unclassified(self):
        parsed = parse_taxonomy(['Unclassified'] + [''] * 6)
        self.assertEqual(parsed.path, ())
        self.assertEqual(parsed.discarded, ())

    def test_invalid_prefix(self):
        with self.assertRaises(ValueError):
            parse_taxonomy(['k__Bacteria','c__wrong','','','','',''])
        with self.assertRaises(ValueError):
            parse_taxonomy(['k__Bacteria','','','','','','o__wrong'])


if __name__ == '__main__':
    unittest.main()
