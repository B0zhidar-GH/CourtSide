from django.test import SimpleTestCase
from rankings.points import get_points


class GetPointsTest(SimpleTestCase):

    def test_250_series_points(self):

        self.assertEqual(get_points(250, 1), 250)
        self.assertEqual(get_points(250, 2), 150)
        self.assertEqual(get_points(250, 3), 75)
        self.assertEqual(get_points(250, 4), 35)
        self.assertEqual(get_points(250, 5), 10)

    def test_500_series_points(self):
        self.assertEqual(get_points(500, 1), 500)
        self.assertEqual(get_points(500, 2), 300)
        self.assertEqual(get_points(500, 3), 150)
        self.assertEqual(get_points(500, 4), 75)
        self.assertEqual(get_points(500, 5), 20)

    def test_1000_series_points(self):
        self.assertEqual(get_points(1000, 1), 1000)
        self.assertEqual(get_points(1000, 2), 600)
        self.assertEqual(get_points(1000, 3), 300)
        self.assertEqual(get_points(1000, 4), 150)
        self.assertEqual(get_points(1000, 5), 40)

    def test_2000_series_points(self):
        self.assertEqual(get_points(2000, 1), 2000)
        self.assertEqual(get_points(2000, 2), 1200)
        self.assertEqual(get_points(2000, 3), 600)
        self.assertEqual(get_points(2000, 4), 300)
        self.assertEqual(get_points(2000, 5), 80)

    def test_other_positions_receive_default_points(self):

        self.assertEqual(get_points(250, 10), 10)
        self.assertEqual(get_points(500, 10), 20)
        self.assertEqual(get_points(1000, 10), 40)
        self.assertEqual(get_points(2000, 10), 80)



    def test_unknown_category(self):
        self.assertEqual(get_points(999, 1), 0)



