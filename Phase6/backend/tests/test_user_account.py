"""
test_user_account.py - white box tests for user_account.py (plan section 3.6).
"""
from user_account import UserAccount
from helpers import account_line


class TestUserAccount:
    def test_attributes_set(self):
        account = UserAccount("Alice", "FS", 1000)
        assert (account.username, account.user_type, account.credit_cents) == ("Alice", "FS", 1000)

    def test_from_file_line(self):
        account = UserAccount.from_file_line(account_line("Alice", "FS", 1000))
        assert (account.username, account.user_type, account.credit_cents) == ("Alice", "FS", 1000)

    def test_to_file_line_exact_layout(self):
        """28 characters, Alice padded to 15, space, FS, space, 000010.00."""
        line = UserAccount("Alice", "FS", 1000).to_file_line()
        assert len(line) == 28
        assert line == "Alice".ljust(15) + " " + "FS" + " " + "000010.00"

    def test_round_trip(self):
        line = account_line("Alice", "FS", 1000)
        assert UserAccount.from_file_line(line).to_file_line() == line

    def test_can_afford_less_than_balance(self):
        assert UserAccount("A", "FS", 1000).can_afford(500) is True

    def test_cannot_afford_more_than_balance(self):
        assert UserAccount("A", "FS", 1000).can_afford(1001) is False

    def test_can_afford_exact_balance(self):
        assert UserAccount("A", "FS", 1000).can_afford(1000) is True
