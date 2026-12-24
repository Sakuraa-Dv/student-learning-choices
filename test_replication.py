"""Regression checks using only invented responses and temporary files."""
import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from analysis import analyse, cohorts, demo, read_private


class ReplicationChecks(unittest.TestCase):
    def test_negative_values_fail_before_filtering(self):
        for field in ('minutes', 'hours'):
            with self.subTest(field=field):
                data = demo()
                data.loc[0, field] = -1
                with self.assertRaisesRegex(ValueError, 'negative'):
                    cohorts(data)

    def test_missing_values_only_affect_relevant_questions(self):
        data = demo().iloc[:4].copy()
        data['minutes'] = [None, 30, 30, 30]
        data['hours'] = [10, None, 10, 10]
        data['pathway'] = '2'
        data['delivery'] = ['Recording', 'Recording', None, 'Live on campus']
        data['multitask'] = ['yes', 'no', 'yes', None]
        flow, q1, q2, q3 = cohorts(data)
        self.assertEqual(flow, [4, 3, 3, 2])
        self.assertEqual(q1.index.tolist(), [3])
        self.assertEqual(q2.index.tolist(), [0, 1, 2])
        self.assertEqual(q3.index.tolist(), [3])

    def test_csv_projection_and_ambiguous_headers(self):
        headers = [
            'Unrelated field', 'Do you multi-task in lectures?',
            'Which learning pathway did you CHOOSE?',
            'Which delivery of the Revision Lecture did you CHOOSE?',
            'On average, how long does it take you to get to campus?',
            'On average, how many hours a week do you spend in paid employment?',
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'example.csv'
            with path.open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(headers)
                writer.writerow(['omit', ' yes ', '2', 'Recording', '21', '0.5'])
            self.assertEqual(read_private(path).iloc[0].to_dict(), {
                'minutes': 21, 'hours': 0.5, 'pathway': '2',
                'delivery': 'Recording', 'multitask': 'yes',
            })
            for invalid in (headers[:-1], headers + [headers[-1]]):
                with path.open('w', newline='') as stream:
                    csv.writer(stream).writerow(invalid)
                with self.assertRaisesRegex(ValueError, 'one matching column'):
                    read_private(path)

    def test_seeded_analysis_matches_synthetic_baseline(self):
        output = io.StringIO()
        with redirect_stdout(output):
            analyse(demo())
        result = output.getvalue()
        self.assertIn('Q1 n=326', result)
        self.assertIn('Difference -2.38 min | 95% CI [-7.99, 3.23]', result)
        self.assertIn('Q2 n=676 | chi-square(4)=1.682', result)
        self.assertIn('Q3 n=674 | chi-square=6.166', result)
        self.assertIn('Cramer V=0.055', result)
