"""
test_file_formats.py - white box tests for file_formats.py (plan section 3.7).
"""
import pytest

from file_formats import pad_right, split_off_right_field, parse_money, format_money


class TestPadRight:
    def test_FFPAD01_pads_short_text(self):
        """ID FFPAD-01"""
        assert pad_right("abc", 6) == "abc   " and len(pad_right("abc", 6)) == 6

    def test_FFPAD02_cuts_long_text(self):
        """ID FFPAD-02"""
        assert pad_right("abcdef", 3) == "abc"

    def test_FFPAD03_empty_text(self):
        """ID FFPAD-03"""
        assert pad_right("", 4) == "    "


class TestSplitOffRightField:
    def test_FFSPL01_splits_last_field(self):
        """ID FF-SPL01"""
        assert split_off_right_field("Halo Bob 019.99", 6) == ("Halo Bob", "019.99")

    def test_FFSPL02_text_shorter_than_width(self):
        """ID FF-SPL02: no error; everything comes back as the field."""
        assert split_off_right_field("ab", 15) == ("", "ab")


class TestParseMoney:
    def test_FFMON01_dollars_and_cents(self):
        """ID FFMON01"""
        assert parse_money("019.99") == 1999

    def test_FFMON02_one_decimal_digit(self):
        """ID FFMON02"""
        assert parse_money("19.5") == 1950

    def test_FFMON03_no_decimal_part(self):
        """ID FFMON03"""
        assert parse_money("100") == 10000

    def test_FFMON04_empty_text(self):
        """ID FFMON04"""
        assert parse_money("") == 0


class TestFormatMoney:
    def test_FFFMT01_price_width_6(self):
        """ID FFFMT-01"""
        assert format_money(1999, 6) == "019.99"

    def test_FFFMT02_zero_width_9(self):
        """ID FFFMT-02"""
        assert format_money(0, 9) == "000000.00"

    def test_FFFMT03_value_too_big_for_field_is_rejected(self):
        """ID FFFMT-03: 1,000,000.00 needs 10 characters; it must not be silently written to a
        9-character field (it should be rejected or reported)."""
        with pytest.raises(Exception):
            format_money(100000000, 9)
