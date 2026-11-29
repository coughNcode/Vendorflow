import unittest
from market.routing import distance_km, rank


class RoutingTests(unittest.TestCase):
    def store(self, i, lat=30.35, rel=4, stock=None, approved=True):
        return dict(
            id=i,
            name=str(i),
            approved=approved,
            lat=lat,
            lon=76.37,
            reliability=rel,
            stock=stock if stock is not None else {1: 5, 2: 5},
        )

    def test_zero_distance(self):
        self.assertEqual(distance_km(30.35, 76.37, 30.35, 76.37), 0)

    def test_one_degree(self):
        self.assertAlmostEqual(distance_km(0, 0, 1, 0), 111.195, places=2)

    def test_full_basket(self):
        self.assertEqual(
            [
                x["id"]
                for x in rank(
                    [self.store(1, stock={1: 5}), self.store(2)],
                    {1: 1, 2: 1},
                    30.35,
                    76.37,
                )
            ],
            [2],
        )

    def test_unapproved(self):
        self.assertEqual(
            rank([self.store(1, approved=False)], {1: 1}, 30.35, 76.37), []
        )

    def test_stock_quantity(self):
        self.assertEqual(rank([self.store(1)], {1: 6}, 30.35, 76.37), [])

    def test_score(self):
        self.assertAlmostEqual(
            rank([self.store(1, rel=5)], {1: 1}, 30.35, 76.37)[0]["score"], 1
        )

    def test_nearer_first(self):
        self.assertEqual(
            rank([self.store(1, lat=30.4), self.store(2)], {1: 1}, 30.35, 76.37)[0][
                "id"
            ],
            2,
        )

    def test_tie_break(self):
        self.assertEqual(
            rank([self.store(2), self.store(1)], {1: 1}, 30.35, 76.37)[0]["id"], 1
        )

    def test_invalid_coordinates(self):
        with self.assertRaises(ValueError):
            rank([self.store(1)], {1: 1}, float("nan"), 76.37)

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            rank([self.store(1)], {1: 0}, 30.35, 76.37)


if __name__ == "__main__":
    unittest.main()
