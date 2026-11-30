"""
test_back_end.py - white box tests for back_end.py (statement coverage, plan section 3.1).
Test names start with the ID from the Phase 5 test case table.
"""
import pytest

import transaction as codes
from back_end import BackEnd
from error_log import FatalError
from game_listing import GameListing
from master_files import MasterFiles
from transaction import Transaction
from user_account import UserAccount
from helpers import (FakeLog, txn_user, txn_sell, txn_buy, txn_refund, write_lines)


def new_back_end():
    """Return a BackEnd with empty master data and a FakeLog, plus those two objects."""
    master = MasterFiles()
    log = FakeLog()
    return BackEnd(master, log), master, log


def add_user(master, name, user_type="FS", cents=0):
    """Put one account into the master data."""
    master.accounts[name] = UserAccount(name, user_type, cents)


HANDLERS = ["apply_create", "apply_add_credit", "apply_sell", "apply_buy",
            "apply_delete", "apply_refund", "apply_end_of_session"]


def assert_dispatches_to(monkeypatch, code, expected_handler):
    """Replace every handler with a spy, apply a transaction and check only one was called."""
    back_end, _, _ = new_back_end()
    called = []
    for name in HANDLERS:
        monkeypatch.setattr(back_end, name, lambda txn, n=name: called.append((n, txn)))
    txn = Transaction(code, "raw")
    back_end.apply(txn)
    assert called == [(expected_handler, txn)]


class TestBackEndInit:
    def test_BEINIT01_keeps_master_and_log(self):
        """ID BEINIT01: __init__ stores the objects it is given."""
        master, log = MasterFiles(), FakeLog()
        back_end = BackEnd(master, log)
        assert back_end.master is master
        assert back_end.log is log


class TestBackEndProcessFile:
    def test_BEPF01_two_valid_lines_applied(self, tmp_path):
        """ID BEPF-01: a create then an add credit for that user are both applied."""
        path = write_lines(tmp_path / "m.txt", [txn_user("01", "NewUser", "FS", 0),
                                                txn_user("06", "NewUser", "FS", 1000)])
        back_end, master, log = new_back_end()
        back_end.process_file(path)
        assert master.accounts["NewUser"].credit_cents == 1000
        assert log.calls == []

    def test_BEPF02_blank_lines_skipped(self, tmp_path):
        """ID BEPF-02: blank and spaces-only lines between valid lines are ignored."""
        path = write_lines(tmp_path / "m.txt", [txn_user("01", "NewUser", "FS", 0), "",
                                                "     ", txn_user("06", "NewUser", "FS", 500)])
        back_end, master, log = new_back_end()
        back_end.process_file(path)
        assert master.accounts["NewUser"].credit_cents == 500
        assert log.calls == []

    def test_BEPF03_crlf_line_endings(self, tmp_path):
        """ID BEPF-03: Windows line endings give the same result as BEPF-01."""
        path = tmp_path / "m.txt"
        text = txn_user("01", "NewUser", "FS", 0) + "\r\n" + txn_user("06", "NewUser", "FS", 1000) + "\r\n"
        path.write_bytes(text.encode())
        back_end, master, log = new_back_end()
        back_end.process_file(str(path))
        assert master.accounts["NewUser"].credit_cents == 1000
        assert log.calls == []

    def test_BEPF04_empty_file(self, tmp_path):
        """ID BEPF-04: an empty file applies nothing and reports nothing."""
        path = write_lines(tmp_path / "m.txt", [])
        back_end, master, log = new_back_end()
        back_end.process_file(path)
        assert master.accounts == {} and log.calls == []

    def test_BEPF05_missing_file_raises_fatal_error(self, tmp_path):
        """ID BEPF-05: a file name that does not exist stops the Back End with FatalError."""
        back_end, _, _ = new_back_end()
        with pytest.raises(FatalError):
            back_end.process_file(str(tmp_path / "does_not_exist.txt"))


class TestBackEndApply:
    def test_BEAP01_code_01_goes_to_apply_create(self, monkeypatch):
        """ID BEAP-01"""
        assert_dispatches_to(monkeypatch, codes.CREATE, "apply_create")

    def test_BEAP02_code_06_goes_to_apply_add_credit(self, monkeypatch):
        """ID BEAP02"""
        assert_dispatches_to(monkeypatch, codes.ADD_CREDIT, "apply_add_credit")

    def test_BEAP03_code_03_goes_to_apply_sell(self, monkeypatch):
        """ID BEAP03"""
        assert_dispatches_to(monkeypatch, codes.SELL, "apply_sell")

    def test_BEAP04_code_04_goes_to_apply_buy(self, monkeypatch):
        """ID BEAP04"""
        assert_dispatches_to(monkeypatch, codes.BUY, "apply_buy")

    def test_BEAP05_code_02_goes_to_apply_delete(self, monkeypatch):
        """ID BEAP05"""
        assert_dispatches_to(monkeypatch, codes.DELETE, "apply_delete")

    def test_BEAP06_code_05_goes_to_apply_refund(self, monkeypatch):
        """ID BEAP06"""
        assert_dispatches_to(monkeypatch, codes.REFUND, "apply_refund")

    def test_BEAP07_code_00_goes_to_apply_end_of_session(self, monkeypatch):
        """ID BEAP07"""
        assert_dispatches_to(monkeypatch, codes.END_OF_SESSION, "apply_end_of_session")

    def test_BEAP08_unknown_code_is_logged_not_crashed(self):
        """ID BEAP08: a transaction with unknown code '99' is logged and processing can continue."""
        back_end, _, log = new_back_end()
        back_end.apply(Transaction("99", "99 unknown"))   # must not raise
        assert len(log.calls) == 1


class TestBackEndCreate:
    def test_BECRE01_new_user_added(self):
        """ID BECRE01"""
        back_end, master, log = new_back_end()
        back_end.apply_create(Transaction.parse(txn_user("01", "NewUser", "FS", 0)))
        account = master.accounts["NewUser"]
        assert (account.username, account.user_type, account.credit_cents) == ("NewUser", "FS", 0)
        assert log.calls == []

    def test_BECRE02_duplicate_user_logged_and_unchanged(self):
        """ID BECRE02"""
        back_end, master, log = new_back_end()
        add_user(master, "Bob", "SS", 700)
        back_end.apply_create(Transaction.parse(txn_user("01", "Bob", "FS", 0)))
        assert log.calls[0][0] == "Duplicate user"
        assert (master.accounts["Bob"].user_type, master.accounts["Bob"].credit_cents) == ("SS", 700)


class TestBackEndAddCredit:
    def test_BEADD01_balance_increases(self):
        """ID BEADD01: 10.00 + 5.00 = 15.00."""
        back_end, master, log = new_back_end()
        add_user(master, "Bob", "SS", 1000)
        back_end.apply_add_credit(Transaction.parse(txn_user("06", "Bob", "SS", 500)))
        assert master.accounts["Bob"].credit_cents == 1500
        assert log.calls == []

    def test_BEADD02_unknown_user_logged(self):
        """ID BEADD02"""
        back_end, master, log = new_back_end()
        add_user(master, "Bob", "SS", 1000)
        back_end.apply_add_credit(Transaction.parse(txn_user("06", "Ghost", "SS", 500)))
        assert log.calls[0][0] == "Unknown user"
        assert master.accounts["Bob"].credit_cents == 1000


class TestBackEndSell:
    def test_BESELL01_listing_added(self):
        """ID BESELL01: Halo sold by Bob at 19.99."""
        back_end, master, _ = new_back_end()
        back_end.apply_sell(Transaction.parse(txn_sell("Halo", "Bob", 1999)))
        assert len(master.listings) == 1
        listing = master.listings[0]
        assert (listing.game_name, listing.seller, listing.price_cents) == ("Halo", "Bob", 1999)


class TestBackEndBuy:
    def make(self, buyer_cents, seller_cents=0, listing=True):
        back_end, master, log = new_back_end()
        add_user(master, "Alice", "FS", buyer_cents)
        add_user(master, "Bob", "SS", seller_cents)
        if listing:
            master.listings.append(GameListing("Halo", "Bob", 1999))
        return back_end, master, log

    def buy(self, back_end, name="Halo", seller="Bob", buyer="Alice", cents=1999):
        back_end.apply_buy(Transaction.parse(txn_buy(name, seller, buyer, cents)))

    def test_BEBUY01_purchase_moves_money_and_game(self):
        """ID BEBUY01: buyer 50.00, seller 0.00, game 19.99."""
        back_end, master, log = self.make(5000)
        self.buy(back_end)
        assert master.accounts["Alice"].credit_cents == 3001
        assert master.accounts["Bob"].credit_cents == 1999
        assert master.collection == [("Alice", "Halo")]
        assert log.calls == []

    def test_BEBUY02_unknown_buyer(self):
        """ID BEBUY02"""
        back_end, master, log = self.make(5000)
        self.buy(back_end, buyer="Ghost")
        assert log.calls[0][0] == "Unknown user"
        assert master.accounts["Bob"].credit_cents == 0 and master.collection == []

    def test_BEBUY03_unknown_seller(self):
        """ID BEBUY03"""
        back_end, master, log = self.make(5000)
        self.buy(back_end, seller="Ghost")
        assert log.calls[0][0] == "Unknown user"
        assert master.accounts["Alice"].credit_cents == 5000

    def test_BEBUY04_buyer_cannot_afford(self):
        """ID BEBUY04: buyer has 10.00, game costs 19.99."""
        back_end, master, log = self.make(1000)
        self.buy(back_end)
        assert log.calls[0][0] == "Negative balance"
        assert master.accounts["Alice"].credit_cents == 1000
        assert master.accounts["Bob"].credit_cents == 0 and master.collection == []

    def test_BEBUY05_balance_exactly_equals_price(self):
        """ID BEBUY05 (boundary): purchase succeeds and the buyer ends with 0.00."""
        back_end, master, log = self.make(1999)
        self.buy(back_end)
        assert master.accounts["Alice"].credit_cents == 0
        assert master.collection == [("Alice", "Halo")] and log.calls == []

    def test_BEBUY06_game_no_listing_offers_is_rejected(self):
        """ID BEBUY06: 'Ghost Game' is not offered by Bob; it should be logged and no money moves
        (the plan says to confirm with the TA whether the Back End must check this)."""
        back_end, master, log = self.make(5000)
        self.buy(back_end, name="Ghost Game")
        assert len(log.calls) == 1
        assert master.accounts["Alice"].credit_cents == 5000
        assert master.accounts["Bob"].credit_cents == 0 and master.collection == []


class TestBackEndDelete:
    def test_BEDEL01_user_listing_and_game_removed_others_untouched(self):
        """ID BEDEL01"""
        back_end, master, log = new_back_end()
        add_user(master, "Bob", "SS", 100)
        add_user(master, "Alice", "FS", 200)
        master.listings = [GameListing("Halo", "Bob", 1999), GameListing("Doom", "Alice", 999)]
        master.collection = [("Bob", "Zelda"), ("Alice", "Halo")]
        back_end.apply_delete(Transaction.parse(txn_user("02", "Bob", "SS", 100)))
        assert "Bob" not in master.accounts and "Alice" in master.accounts
        assert [g.game_name for g in master.listings] == ["Doom"]
        assert master.collection == [("Alice", "Halo")]
        assert log.calls == []

    def test_BEDEL02_unknown_user_logged(self):
        """ID BEDEL02"""
        back_end, master, log = new_back_end()
        add_user(master, "Alice", "FS", 200)
        back_end.apply_delete(Transaction.parse(txn_user("02", "Ghost", "SS", 0)))
        assert log.calls[0][0] == "Unknown user"
        assert list(master.accounts) == ["Alice"]


class TestBackEndRefund:
    def make(self, buyer_cents=0, seller_cents=2000):
        back_end, master, log = new_back_end()
        add_user(master, "Alice", "BS", buyer_cents)
        add_user(master, "Bob", "SS", seller_cents)
        return back_end, master, log

    def refund(self, back_end, buyer="Alice", seller="Bob", cents=500):
        back_end.apply_refund(Transaction.parse(txn_refund(buyer, seller, cents)))

    def test_BEREF01_credit_moves_from_seller_to_buyer(self):
        """ID BEREF01: seller 20.00, buyer 0.00, refund 5.00."""
        back_end, master, log = self.make()
        self.refund(back_end)
        assert master.accounts["Bob"].credit_cents == 1500
        assert master.accounts["Alice"].credit_cents == 500
        assert log.calls == []

    def test_BEREF02_unknown_buyer(self):
        """ID BEREF02"""
        back_end, master, log = self.make()
        self.refund(back_end, buyer="Ghost")
        assert log.calls[0][0] == "Unknown user"
        assert master.accounts["Bob"].credit_cents == 2000

    def test_BEREF03_unknown_seller(self):
        """ID BEREF03"""
        back_end, master, log = self.make()
        self.refund(back_end, seller="Ghost")
        assert log.calls[0][0] == "Unknown user"
        assert master.accounts["Alice"].credit_cents == 0

    def test_BEREF04_seller_cannot_cover_refund(self):
        """ID BEREF04: seller has 2.00, refund 5.00."""
        back_end, master, log = self.make(seller_cents=200)
        self.refund(back_end)
        assert log.calls[0][0] == "Negative balance"
        assert master.accounts["Bob"].credit_cents == 200
        assert master.accounts["Alice"].credit_cents == 0

    def test_BEREF05_seller_balance_exactly_equals_refund(self):
        """ID BEREF05 (boundary): refund succeeds and the seller ends with 0.00."""
        back_end, master, log = self.make(seller_cents=500)
        self.refund(back_end)
        assert master.accounts["Bob"].credit_cents == 0
        assert master.accounts["Alice"].credit_cents == 500 and log.calls == []


class TestBackEndEndOfSession:
    def test_BEEOS01_changes_nothing(self):
        """ID BEEOS01"""
        back_end, master, log = new_back_end()
        add_user(master, "Bob", "SS", 100)
        master.listings.append(GameListing("Halo", "Bob", 1999))
        master.collection.append(("Bob", "Doom"))
        result = back_end.apply_end_of_session(Transaction.parse(txn_user("00", "Bob", "SS", 100)))
        assert result is None
        assert master.accounts["Bob"].credit_cents == 100
        assert len(master.listings) == 1 and master.collection == [("Bob", "Doom")]
        assert log.calls == []
