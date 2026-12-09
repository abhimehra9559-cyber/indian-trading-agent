"""Consistency checks for the hard-coded stock lists (network-free)."""

import unittest
from collections import Counter

from backend import cyclical, scanner, stock_list
from tradingagents.utils.ticker import normalize_ticker

# Symbols Yahoo returns no data for: renamed, demerged, delisted or never valid.
RETIRED = {"TATAMOTORS", "ZOMATO", "GMRINFRA", "L&TFH", "GSPL", "AARTI", "IPCA"}


class StockListTests(unittest.TestCase):
    def _all_symbols(self):
        sector_symbols = [t for names in cyclical.SECTOR_MAP.values() for t in names]
        return set(scanner.BSE_250) | set(sector_symbols) | set(stock_list.NSE_STOCKS)

    def test_no_retired_symbols_remain(self):
        self.assertEqual(self._all_symbols() & RETIRED, set())

    def test_every_symbol_is_a_valid_nse_ticker(self):
        for symbol in sorted(self._all_symbols()):
            with self.subTest(symbol=symbol):
                self.assertEqual(normalize_ticker(symbol), f"{symbol}.NS")

    def test_universes_have_no_duplicates(self):
        for name in ("NIFTY_100", "BSE_250"):
            with self.subTest(universe=name):
                counts = Counter(getattr(scanner, name))
                self.assertEqual([s for s, n in counts.items() if n > 1], [])

    def test_a_stock_belongs_to_one_sector(self):
        counts = Counter(t for names in cyclical.SECTOR_MAP.values() for t in names)
        self.assertEqual([s for s, n in counts.items() if n > 1], [])

    def test_tata_motors_successors_replace_the_old_symbol(self):
        self.assertIn("TMPV", scanner.NIFTY_50)
        # analyze_sector_rotation() reads only the first five names.
        self.assertIn("TMPV", cyclical.SECTOR_MAP["Auto"][:5])
        self.assertIn("TMCV", cyclical.SECTOR_MAP["Auto"])
        self.assertEqual([r["ticker"] for r in stock_list.search_stocks("tata motors")], ["TMPV", "TMCV"])
        # The old ticker still finds its successor in the offline search.
        self.assertEqual([r["ticker"] for r in stock_list.search_stocks("TATAMOTORS")], ["TMPV"])


if __name__ == "__main__":
    unittest.main()
