import time
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from vpn_status import StatusUnavailable
from vpn_visitor import check_visitor_ip


class Visitor(unittest.TestCase):
    def setUp(self):
        db = MagicMock()
        db.InvalidDatabaseError = ValueError
        self.db = db.open_database.return_value.__enter__.return_value
        self.meta = SimpleNamespace(
            database_type="GeoIP2-Anonymous-IP", build_epoch=time.time(), ip_version=6
        )
        self.db.metadata.return_value = self.meta
        modules = patch.dict("sys.modules", maxminddb=db)
        modules.start()
        self.addCleanup(modules.stop)

    def test_vpn(self):
        self.db.get.return_value = {"is_anonymous_vpn": True}
        self.assertEqual(check_visitor_ip("::ffff:1.2.3.4", "db"), "Connected")
        self.db.get.assert_called_with("1.2.3.4")

    def test_non_vpn(self):
        for record in (
            None,
            {},
            {"is_hosting_provider": True},
            {"is_public_proxy": True},
            {"is_tor_exit_node": True},
        ):
            self.db.get.return_value = record
            self.assertEqual(
                check_visitor_ip("2606:4700:4700::1111", "db"), "Not connected"
            )

    def test_reject_invalid_addresses(self):
        for ip in (
            "localhost",
            "10.0.0.1",
            "127.0.0.1",
            "1.2.3.4, 1.2.3.5",
            "::1",
            "ff02::1",
            "fe80::1%eth0",
        ):
            with self.subTest(ip=ip), self.assertRaises(StatusUnavailable):
                check_visitor_ip(ip, "db")
        self.db.get.assert_not_called()

    def test_stale(self):
        self.meta.build_epoch -= 31 * 86400
        with self.assertRaises(StatusUnavailable):
            check_visitor_ip("1.2.3.4", "db")

    def test_wrong_database(self):
        self.meta.database_type = "GeoIP2-City"
        with self.assertRaises(StatusUnavailable):
            check_visitor_ip("1.2.3.4", "db")

    def test_bad_value(self):
        self.db.get.return_value = {"is_anonymous_vpn": "false"}
        with self.assertRaises(StatusUnavailable):
            check_visitor_ip("1.2.3.4", "db")
