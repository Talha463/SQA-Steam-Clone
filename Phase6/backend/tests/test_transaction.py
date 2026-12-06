"""
test_transaction.py - white box tests for transaction.py (plan section 3.5).
"""
import pytest

from transaction import Transaction
from helpers import txn_user, txn_sell, txn_buy, txn_refund


class TestTransactionInit:
    def test_defaults(self):
        txn = Transaction("01", "raw text")
        assert (txn.code, txn.raw_line) == ("01", "raw text")
        assert txn.username is None and txn.user_type is None
        assert txn.seller is None and txn.game_name is None
        assert txn.amount_cents == 0


class TestTransactionParse:
    def test_create(self):
        txn = Transaction.parse(txn_user("01", "NewUser", "FS", 0))
        assert (txn.code, txn.username, txn.user_type, txn.amount_cents) == ("01", "NewUser", "FS", 0)

    def test_delete(self):
        txn = Transaction.parse(txn_user("02", "Bob", "SS", 0))
        assert (txn.code, txn.username, txn.user_type) == ("02", "Bob", "SS")

    def test_add_credit(self):
        txn = Transaction.parse(txn_user("06", "Bob", "SS", 10000))
        assert (txn.code, txn.username, txn.amount_cents) == ("06", "Bob", 10000)

    def test_end_of_session(self):
        txn = Transaction.parse(txn_user("00", "END", "AA", 0))
        assert (txn.code, txn.username) == ("00", "END")

    def test_sell(self):
        txn = Transaction.parse(txn_sell("Halo", "Bob", 1999))
        assert (txn.code, txn.game_name, txn.seller, txn.amount_cents) == ("03", "Halo", "Bob", 1999)

    def test_buy(self):
        txn = Transaction.parse(txn_buy("Halo", "Bob", "Alice", 1999))
        assert (txn.game_name, txn.seller, txn.username, txn.amount_cents) == ("Halo", "Bob", "Alice", 1999)

    def test_refund(self):
        txn = Transaction.parse(txn_refund("Alice", "Bob", 500))
        assert (txn.username, txn.seller, txn.amount_cents) == ("Alice", "Bob", 500)

    def test_unknown_code(self):
        with pytest.raises(ValueError):
            Transaction.parse("99 whatever")

    def test_game_name_with_spaces_and_both_name_widths(self):
        """25-wide and 26-wide name fields give the same fields in a 03 and a 04 line."""
        for width in (25, 26):
            sell = Transaction.parse(txn_sell("Stardew Valley", "Bob", 1550, name_width=width))
            assert (sell.game_name, sell.seller, sell.amount_cents) == ("Stardew Valley", "Bob", 1550)
            buy = Transaction.parse(txn_buy("Stardew Valley", "Bob", "Alice", 1550, name_width=width))
            assert (buy.game_name, buy.seller, buy.username, buy.amount_cents) == (
                "Stardew Valley", "Bob", "Alice", 1550)

    def test_line_that_is_only_a_00_code(self):
        """No crash, empty username, amount 0."""
        txn = Transaction.parse("00")
        assert (txn.code, txn.username, txn.amount_cents) == ("00", "", 0)
