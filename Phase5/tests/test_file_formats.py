"""
test_file_formats.py - white box tests for file_formats.py (plan section 3.7).
"""
import pytest

from file_formats import pad_right, split_off_right_field, parse_money, format_money


class TestPadRight:
    def test_pads_short_text(self):
        assert pad_right("abc", 6) == "abc   " and len(pad_right("abc", 6)) == 6

    def test_cuts_long_text(self):
        assert pad_right("abcdef", 3) == "abc"

    def test_empty_text(self):
        assert pad_right("", 4) == "    "


class TestSplitOffRightField:
    def test_splits_last_field(self):
        assert split_off_right_field("Halo Bob 019.99", 6) == ("Halo Bob", "019.99")

    def test_text_shorter_than_width(self):
        """No error; everything comes back as the field."""
        assert split_off_right_field("ab", 15) == ("", "ab")


class TestParseMoney:
    def test_dollars_and_cents(self):
        assert parse_money("019.99") == 1999

    def test_one_decimal_digit(self):
        assert parse_money("19.5") == 1950

    def test_no_decimal_part(self):
        assert parse_money("100") == 10000

    def test_empty_text(self):
        assert parse_money("") == 0


class TestFormatMoney:
    def test_price_width_6(self):
        assert format_money(1999, 6) == "019.99"

    def test_zero_width_9(self):
        assert format_money(0, 9) == "000000.00"

    def test_value_too_big_for_field_is_rejected(self):
        """1,000,000.00 needs 10 characters; it must not be silently written to a
        9-character field (it should be rejected or reported)."""
        with pytest.raises(Exception):
            format_money(100000000, 9)
