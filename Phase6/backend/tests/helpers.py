"""
helpers.py - small builders shared by the tests.

The line builders are written independently of the Back End code (they do not call
pad_right/format_money) so a bug in the Back End cannot hide itself in the test data.
All lines follow the fixed-width layout of the project specification.
"""


def money(cents, width):
    """Return cents as a zero-filled money field, e.g. 1999 -> '019.99' for width 6."""
    return f"{cents // 100}.{cents % 100:02d}".rjust(width, "0")


def account_line(name, user_type, cents):
    """UUUUUUUUUUUUUUU TT CCCCCCCCC"""
    return name.ljust(15) + " " + user_type + " " + money(cents, 9)


def listing_line(name, seller, cents, name_width=26):
    """GAMENAME SSSSSSSSSSSSSSS PPPPPP"""
    return name.ljust(name_width) + " " + seller.ljust(15) + " " + money(cents, 6)


def collection_line(game, owner, name_width=26):
    """GAMENAME OOOOOOOOOOOOOOO"""
    return game.ljust(name_width) + " " + owner.ljust(15)


def txn_user(code, name, user_type, cents):
    """XX UUUUUUUUUUUUUUU TT CCCCCCCCC  (codes 00, 01, 02, 06)"""
    return code + " " + name.ljust(15) + " " + user_type + " " + money(cents, 9)


def txn_sell(name, seller, cents, name_width=26):
    """03 GAMENAME SSSSSSSSSSSSSSS PPPPPP"""
    return "03 " + name.ljust(name_width) + " " + seller.ljust(15) + " " + money(cents, 6)


def txn_buy(name, seller, buyer, cents, name_width=26):
    """04 GAMENAME SSSSSSSSSSSSSSS UUUUUUUUUUUUUUU PPPPPP"""
    return ("04 " + name.ljust(name_width) + " " + seller.ljust(15) + " "
            + buyer.ljust(15) + " " + money(cents, 6))


def txn_refund(buyer, seller, cents):
    """05 UUUUUUUUUUUUUUU SSSSSSSSSSSSSSS CCCCCCCCC"""
    return "05 " + buyer.ljust(15) + " " + seller.ljust(15) + " " + money(cents, 9)


def write_lines(path, lines):
    """Write lines to a file with \\n endings and return the path as a string."""
    with open(path, "w", newline="") as handle:
        for line in lines:
            handle.write(line + "\n")
    return str(path)


def read_lines(path):
    """Return the lines of a file without line endings."""
    with open(path, "r", newline="") as handle:
        return handle.read().splitlines()


class FakeLog:
    """Stands in for ErrorLog and remembers every constraint failure it is given."""

    def __init__(self):
        self.calls = []   # (error_type, description, transaction_line)

    def log_constraint_failure(self, error_type, description, transaction_line):
        self.calls.append((error_type, description, transaction_line))

    def log_fatal(self, error_type, description, filename):
        self.calls.append((error_type, description, filename))
