import unittest
from yield_curve_interpolator import run


class TestTool(unittest.TestCase):
    def base(self, **extra):
        d=dict(nodes=[dict(years=1,discount_factor=.95),dict(years=3,discount_factor=.81)],query_years=[2]);d.update(extra);return d
    def test_log_midpoint(self):
        self.assertAlmostEqual(run(self.base())['points'][0]['discount_factor'],(.95*.81)**.5)
    def test_endpoint(self):
        self.assertAlmostEqual(run(self.base(query_years=[3]))['points'][0]['discount_factor'],.81)
    def test_zero_rate_linear(self):
        r=run(self.base(method='linear-zero'))['points'][0]
        import math
        self.assertAlmostEqual(r['continuous_zero_rate'],(-math.log(.95)-math.log(.81)/3)/2)
    def test_reject_extrapolation(self):
        with self.assertRaises(ValueError): run(self.base(query_years=[4]))
    def test_extrapolation_flag(self):
        self.assertTrue(run(self.base(query_years=[4],allow_extrapolation=True))['points'][0]['extrapolated'])
    def test_negative_discount(self):
        with self.assertRaises(ValueError): run(self.base(nodes=[dict(years=1,discount_factor=-1),dict(years=2,discount_factor=1)]))
    def test_duplicate(self):
        with self.assertRaises(ValueError): run(self.base(nodes=[dict(years=1,discount_factor=.9),dict(years=1,discount_factor=.8)]))


if __name__ == "__main__":
    unittest.main()
