import unittest
from analysis import cohorts, demo


class SurveyChecks(unittest.TestCase):
    def test_cutoffs_are_inclusive(self):
        a = demo().iloc[:4].copy()
        a['minutes'] = [300,301,20,20]
        a['hours'] = [84,0,85,20]
        a['pathway'] = ['1','2','3','Other']
        a['delivery'] = 'Recording'
        flow, q1, q2, q3 = cohorts(a)
        self.assertEqual(flow,[4,3,2,1])
        self.assertEqual([len(q1),len(q2),len(q3)],[1,3,1])

    def test_invalid_category(self):
        a = demo()
        a.loc[0,'delivery'] = 'unknown'
        with self.assertRaises(ValueError):
            cohorts(a)

    def test_separate_denominators(self):
        a = demo()
        a['pathway'] = '1'
        a['delivery'] = 'Live-stream'
        a.loc[2,'multitask'] = None
        _, q1, q2, q3 = cohorts(a)
        self.assertEqual([len(q1),len(q2),len(q3)],[0,799,798])


if __name__ == '__main__':
    unittest.main()
