"""
test_error_log.py - white box tests for error_log.py (plan section 3.2).
"""
import pytest

from error_log import ErrorLog, FatalError


class TestErrorLog:
    def test_ELCF01_constraint_failure_printed_to_stdout(self, capsys):
        """ID ELCF01"""
        ErrorLog().log_constraint_failure("Duplicate user", "user 'X' already exists", "01 X FS 0.00")
        out = capsys.readouterr().out
        assert out == "ERROR: Duplicate user: user 'X' already exists [transaction: 01 X FS 0.00]\n"

    def test_ELLF01_fatal_printed_to_stderr(self, capsys):
        """ID ELLF01"""
        ErrorLog().log_fatal("Fatal", "cannot read file", "a.txt")
        captured = capsys.readouterr()
        assert captured.err == "ERROR: Fatal: cannot read file [file: a.txt]\n"
        assert captured.out == ""


class TestFatalError:
    def test_ELFE01_can_be_raised_and_keeps_message(self):
        """ID ELFE01"""
        with pytest.raises(Exception) as caught:
            raise FatalError("msg")
        assert isinstance(caught.value, FatalError)
        assert str(caught.value) == "msg"
