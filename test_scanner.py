import unittest
from unittest.mock import patch

import scanner


class ParsePortRangeTests(unittest.TestCase):
    def test_parse_valid_range(self):
        self.assertEqual(scanner.parse_port_range("20-80"), (20, 80))

    def test_rejects_invalid_format(self):
        with self.assertRaises(ValueError):
            scanner.parse_port_range("80")

    def test_rejects_out_of_bounds(self):
        with self.assertRaises(ValueError):
            scanner.parse_port_range("0-70000")


class ResolveServiceTests(unittest.TestCase):
    @patch("scanner.socket.getservbyport", return_value="http")
    def test_resolve_known_service(self, mocked_service):
        self.assertEqual(scanner.resolve_service(80), "http")
        mocked_service.assert_called_once_with(80)

    @patch("scanner.socket.getservbyport", side_effect=OSError)
    def test_resolve_unknown_service(self, _):
        self.assertEqual(scanner.resolve_service(65000), "unknown")


if __name__ == "__main__":
    unittest.main()
