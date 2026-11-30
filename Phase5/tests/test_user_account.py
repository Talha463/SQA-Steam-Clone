"""
test_user_account.py - white box tests for user_account.py (plan section 3.6).
"""
from user_account import UserAccount
from helpers import account_line


class TestUserAccount:
    def test_UAINIT01_attributes_set(self):
        """ID UAINIT-01"""
        account = UserAccount("Alice", "FS", 1000)
        assert (account.username, account.user_type, account.credit_cents) == ("Alice", "FS", 1000)

    def test_UAFROM01_from_file_line(self):
        """ID UAFROM01"""
        account = UserAccount.from_file_line(account_line("Alice", "FS", 1000))
        assert (account.username, account.user_type, account.credit_cents) == ("Alice", "FS", 1000)

    def test_UATO01_to_file_line_exact_layout(self):
        """ID UA-TO01: 28 characters, Alice padded to 15, space, FS, space, 000010.00."""
        line = UserAccount("Alice", "FS", 1000).to_file_line()
        assert len(line) == 28
        assert line == "Alice".ljust(15) + " " + "FS" + " " + "000010.00"

    def test_UART01_round_trip(self):
        """ID UA-RT01"""
        line = account_line("Alice", "FS", 1000)
        assert UserAccount.from_file_line(line).to_file_line() == line

    def test_UAAFF01_can_afford_less_than_balance(self):
        """ID UAAFF-01"""
        assert UserAccount("A", "FS", 1000).can_afford(500) is True

    def test_UAAFF02_cannot_afford_more_than_balance(self):
        """ID UAAFF-02"""
        assert UserAccount("A", "FS", 1000).can_afford(1001) is False

    def test_UAAFF03_can_afford_exact_balance(self):
        """ID UAAFF-03 (boundary)"""
        assert UserAccount("A", "FS", 1000).can_afford(1000) is True
