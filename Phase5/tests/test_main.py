"""
test_main.py - white box tests for main.py (plan section 3.7).
"""
import os

import main as back_end_main
from helpers import (account_line, listing_line, collection_line, txn_user, txn_sell, txn_buy,
                     write_lines, read_lines)


def make_inputs(tmp_path):
    """Create old accounts/games/collection files and a merged transaction file."""
    accounts = write_lines(tmp_path / "old_a.txt", [account_line("Alice", "FS", 1000),
                                                    account_line("Bob", "SS", 0), "END"])
    games = write_lines(tmp_path / "old_g.txt", ["END"])
    collection = write_lines(tmp_path / "old_c.txt", ["END"])
    merged = write_lines(tmp_path / "merged.txt", [
        txn_user("01", "NewUser", "FS", 0),
        txn_user("06", "Alice", "FS", 500),
        txn_sell("Halo", "Bob", 500),
        txn_buy("Halo", "Bob", "Alice", 500),
        txn_user("00", "Alice", "FS", 1000)])
    return merged, accounts, games, collection


class TestMain:
    def test_MN01_wrong_number_of_arguments_prints_usage(self, capsys):
        """ID MN-01: 3 arguments -> usage printed, return 1."""
        assert back_end_main.main(["a", "b", "c"]) == 1
        assert "How to run" in capsys.readouterr().out

    def test_MN02_valid_run_writes_three_output_files(self, tmp_path):
        """ID MN-02: 7 valid file names -> return 0 and the three new files hold the results."""
        merged, accounts, games, collection = make_inputs(tmp_path)
        outputs = [str(tmp_path / n) for n in ("new_a.txt", "new_g.txt", "new_c.txt")]
        assert back_end_main.main([merged, accounts, games, collection] + outputs) == 0
        new_accounts, new_games, new_collection = (read_lines(p) for p in outputs)
        assert new_accounts[:3] == [account_line("Alice", "FS", 1000),   # +5.00 then -5.00
                                    account_line("Bob", "SS", 500),
                                    account_line("NewUser", "FS", 0)]
        assert new_games[0] == listing_line("Halo", "Bob", 500)
        assert new_collection[0] == collection_line("Halo", "Alice")

    def test_MN03_missing_old_accounts_file(self, tmp_path, capsys):
        """ID MN-03: return 2, 'ERROR: Fatal' printed, no output files written."""
        merged, accounts, games, collection = make_inputs(tmp_path)
        outputs = [str(tmp_path / n) for n in ("new_a.txt", "new_g.txt", "new_c.txt")]
        result = back_end_main.main([merged, str(tmp_path / "missing.txt"), games, collection] + outputs)
        assert result == 2
        assert capsys.readouterr().out.startswith("ERROR: Fatal:")
        assert not any(os.path.exists(p) for p in outputs)

    def test_MN04_missing_merged_transaction_file(self, tmp_path, capsys):
        """ID MN-04: return 2 with a fatal error message."""
        merged, accounts, games, collection = make_inputs(tmp_path)
        outputs = [str(tmp_path / n) for n in ("new_a.txt", "new_g.txt", "new_c.txt")]
        result = back_end_main.main([str(tmp_path / "missing_merged.txt"), accounts, games, collection] + outputs)
        assert result == 2
        assert "ERROR" in capsys.readouterr().out
