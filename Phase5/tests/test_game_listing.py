"""
test_game_listing.py - white box tests for game_listing.py (plan section 3.3).
"""
from game_listing import GameListing
from helpers import listing_line


class TestGameListing:
    def test_GLINIT01_attributes_set(self):
        """ID GL-INIT01"""
        listing = GameListing("Halo", "Bob", 1999)
        assert (listing.game_name, listing.seller, listing.price_cents) == ("Halo", "Bob", 1999)

    def test_GLFROM01_from_file_line(self):
        """ID GLFROM01: name padded to 26, seller padded to 15, price 019.99."""
        listing = GameListing.from_file_line(listing_line("Halo", "Bob", 1999, name_width=26))
        assert (listing.game_name, listing.seller, listing.price_cents) == ("Halo", "Bob", 1999)

    def test_GLFROM02_name_with_spaces_and_25_wide_field(self):
        """ID GLFROM02: 'Stardew Valley' in a 25-character name field keeps its space."""
        listing = GameListing.from_file_line(listing_line("Stardew Valley", "Sue", 1550, name_width=25))
        assert (listing.game_name, listing.seller, listing.price_cents) == ("Stardew Valley", "Sue", 1550)

    def test_GLTO01_to_file_line_exact_layout(self):
        """ID GL-TO01: 49 characters, Halo padded to 26, space, Bob padded to 15, space, 019.99."""
        line = GameListing("Halo", "Bob", 1999).to_file_line()
        assert len(line) == 49
        assert line == "Halo".ljust(26) + " " + "Bob".ljust(15) + " " + "019.99"

    def test_GLRT01_round_trip(self):
        """ID GL-RT01: line -> object -> line gives the same fields."""
        original = GameListing("Halo", "Bob", 1999)
        copy = GameListing.from_file_line(original.to_file_line())
        assert (copy.game_name, copy.seller, copy.price_cents) == ("Halo", "Bob", 1999)
