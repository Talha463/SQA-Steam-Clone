"""
conftest.py - lets the tests import the Back End modules that sit one folder above tests/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
