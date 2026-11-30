"""
test_master_files.py - white box tests for master_files.py (plan section 3.4).

PATH COVERAGE METHOD: MasterFiles.find_listing - see class TestFindListingPaths
(IDs MFFINDP1 - MFFINDP7).
"""
import pytest

from error_log import FatalError
from game_listing import GameListing
from master_files import MasterFiles
from user_account import UserAccount
from helpers import (account_line, listing_line, collection_line, write_lines, read_lines)


def populated_master():
    """MasterFiles with one account, one listing and one collection entry."""
    master = MasterFiles()
    master.accounts["Alice"] = UserAccount("Alice", "FS", 1000)
    master.listings.append(GameListing("Halo", "Bob", 1999))
    master.collection.append(("Alice", "Halo"))
    return master


class TestMasterFilesInit:
    def test_MFINIT01_starts_empty(self):
        """ID MF-INIT01"""
        master = MasterFiles()
        assert master.accounts == {} and master.listings == [] and master.collection == []


class TestMasterFilesLoad:
    def test_MFLOAD01_three_valid_files(self, tmp_path):
        """ID MFLOAD-01"""
        accounts = write_lines(tmp_path / "a.txt", [account_line("Alice", "FS", 1000),
                                                    account_line("Bob", "SS", 2500), "END"])
        games = write_lines(tmp_path / "g.txt", [listing_line("Halo", "Bob", 1999),
                                                 listing_line("Doom", "Bob", 999), "END"])
        collection = write_lines(tmp_path / "c.txt", [collection_line("Halo", "Alice"),
                                                      collection_line("Doom", "Alice"), "END"])
        master = MasterFiles()
        master.load(accounts, games, collection)
        assert set(master.accounts) == {"Alice", "Bob"}
        assert master.accounts["Bob"].credit_cents == 2500
        assert [(g.game_name, g.seller, g.price_cents) for g in master.listings] == [
            ("Halo", "Bob", 1999), ("Doom", "Bob", 999)]
        assert master.collection == [("Alice", "Halo"), ("Alice", "Doom")]

    def test_MFLOAD02_missing_accounts_file(self, tmp_path):
        """ID MFLOAD-02"""
        games = write_lines(tmp_path / "g.txt", ["END"])
        collection = write_lines(tmp_path / "c.txt", ["END"])
        with pytest.raises(FatalError):
            MasterFiles().load(str(tmp_path / "missing.txt"), games, collection)

    def test_MFLOAD03_files_with_only_end(self, tmp_path):
        """ID MFLOAD-03"""
        paths = [write_lines(tmp_path / name, ["END"]) for name in ("a.txt", "g.txt", "c.txt")]
        master = MasterFiles()
        master.load(*paths)
        assert master.accounts == {} and master.listings == [] and master.collection == []


class TestMasterFilesSave:
    def test_MFSAVE01_populated_data_written_with_end_lines(self, tmp_path):
        """ID MFSAVE-01"""
        out = [str(tmp_path / n) for n in ("a.txt", "g.txt", "c.txt")]
        populated_master().save(*out)
        accounts, games, collection = (read_lines(p) for p in out)
        assert accounts[0] == account_line("Alice", "FS", 1000)
        assert len(accounts) == 2 and accounts[1].strip() == "END"
        assert games[0] == listing_line("Halo", "Bob", 1999)
        assert len(games) == 2 and games[1].strip() == "END"
        assert collection[0] == collection_line("Halo", "Alice")
        assert len(collection) == 2 and collection[1].strip() == "END"

    def test_MFSAVE02_empty_master_gives_only_end_lines(self, tmp_path):
        """ID MFSAVE-02"""
        out = [str(tmp_path / n) for n in ("a.txt", "g.txt", "c.txt")]
        MasterFiles().save(*out)
        for path in out:
            lines = read_lines(path)
            assert len(lines) == 1 and lines[0].strip() == "END"

    def test_MFRT01_save_then_load_round_trip(self, tmp_path):
        """ID MF-RT-01"""
        out = [str(tmp_path / n) for n in ("a.txt", "g.txt", "c.txt")]
        populated_master().save(*out)
        loaded = MasterFiles()
        loaded.load(*out)
        assert {n: (a.user_type, a.credit_cents) for n, a in loaded.accounts.items()} == {"Alice": ("FS", 1000)}
        assert [(g.game_name, g.seller, g.price_cents) for g in loaded.listings] == [("Halo", "Bob", 1999)]
        assert loaded.collection == [("Alice", "Halo")]


class TestMasterFilesReadLines:
    def test_MFREAD01_stops_at_end_line(self, tmp_path):
        """ID MFREAD-01: 3 data lines, END, then 1 more line."""
        path = write_lines(tmp_path / "f.txt", ["one", "two", "three", "END", "after"])
        assert MasterFiles()._read_lines(path) == ["one", "two", "three"]

    def test_MFREAD02_missing_file_names_the_file(self, tmp_path):
        """ID MFREAD-02"""
        missing = str(tmp_path / "nope.txt")
        with pytest.raises(FatalError) as caught:
            MasterFiles()._read_lines(missing)
        assert missing in str(caught.value)

    def test_MFREAD03_no_end_line_returns_everything(self, tmp_path):
        """ID MFREAD-03"""
        path = write_lines(tmp_path / "f.txt", ["one", "two"])
        assert MasterFiles()._read_lines(path) == ["one", "two"]

    def test_MFREAD04_name_starting_with_END_is_not_the_end_marker(self, tmp_path):
        """ID MFREAD-04: user ENDURANCE sits between two normal users; all 3 must be returned."""
        lines = [account_line("Alice", "FS", 0), account_line("ENDURANCE", "FS", 0),
                 account_line("Bob", "FS", 0), "END"]
        path = write_lines(tmp_path / "a.txt", lines)
        assert MasterFiles()._read_lines(path) == lines[:3]

    def test_MFREAD05_crlf_line_endings_removed(self, tmp_path):
        """ID MFREAD-05"""
        path = tmp_path / "f.txt"
        path.write_bytes(b"one\r\ntwo\r\nEND\r\n")
        assert MasterFiles()._read_lines(str(path)) == ["one", "two"]


class TestMasterFilesWriteLines:
    def test_MFWRITE01_lines_then_end_with_newlines(self, tmp_path):
        """ID MFWRITE01"""
        path = tmp_path / "f.txt"
        MasterFiles()._write_lines(str(path), ["a", "b"], "END")
        assert path.read_bytes() == b"a\nb\nEND\n"

    def test_MFWRITE02_missing_directory_raises_fatal_error(self, tmp_path):
        """ID MFWRITE02"""
        with pytest.raises(FatalError):
            MasterFiles()._write_lines(str(tmp_path / "no_such_dir" / "f.txt"), ["a"], "END")


class TestFindListingStatementCoverage:
    """Statement coverage for find_listing (a subset of the path suite below)."""

    def test_MFFINDS1_listing_present(self):
        """ID MFFIND-S1"""
        master = MasterFiles()
        halo = GameListing("Halo", "Bob", 1999)
        master.listings.append(halo)
        assert master.find_listing("Halo", "Bob") is halo

    def test_MFFINDS2_listing_absent(self):
        """ID MFFIND-S2"""
        master = MasterFiles()
        master.listings.append(GameListing("Halo", "Bob", 1999))
        assert master.find_listing("Doom", "Bob") is None


class TestFindListingPaths:
    """
    PATH COVERAGE SUITE for MasterFiles.find_listing (the method chosen for path coverage).
    find_listing has a for loop, a compound 'and' condition and two returns: 7 distinct paths.
    """

    def test_MFFINDP1_empty_list(self):
        """Path 1: loop runs 0 times, return None."""
        assert MasterFiles().find_listing("Halo", "Bob") is None

    def test_MFFINDP2_name_differs(self):
        """Path 2: 1 iteration, name differs ('and' short-circuits), loop ends, return None."""
        master = MasterFiles()
        master.listings = [GameListing("Halo", "Bob", 1999)]
        assert master.find_listing("Doom", "Bob") is None

    def test_MFFINDP3_name_matches_seller_differs(self):
        """Path 3: 1 iteration, name matches, seller differs, loop ends, return None."""
        master = MasterFiles()
        master.listings = [GameListing("Halo", "Bob", 1999)]
        assert master.find_listing("Halo", "Sue") is None

    def test_MFFINDP4_both_match(self):
        """Path 4: 1 iteration, both match, return the listing."""
        master = MasterFiles()
        halo = GameListing("Halo", "Bob", 1999)
        master.listings = [halo]
        assert master.find_listing("Halo", "Bob") is halo

    def test_MFFINDP5_two_iterations_no_match(self):
        """Path 5: 2 iterations, no match either time, return None."""
        master = MasterFiles()
        master.listings = [GameListing("Halo", "Bob", 1999), GameListing("Doom", "Sue", 999)]
        assert master.find_listing("Zelda", "Al") is None

    def test_MFFINDP6_second_iteration_matches(self):
        """Path 6: iteration 1 fails, iteration 2 matches, return the second listing."""
        master = MasterFiles()
        doom = GameListing("Doom", "Sue", 999)
        master.listings = [GameListing("Halo", "Bob", 1999), doom]
        assert master.find_listing("Doom", "Sue") is doom

    def test_MFFINDP7_first_of_two_identical_listings_returned(self):
        """Path 7: iteration 1 matches, early return; the second identical entry is never reached."""
        master = MasterFiles()
        first, second = GameListing("Halo", "Bob", 1999), GameListing("Halo", "Bob", 1999)
        master.listings = [first, second]
        assert master.find_listing("Halo", "Bob") is first
