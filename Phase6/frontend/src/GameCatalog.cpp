#include "GameCatalog.h"
#include "Format.h"
#include <fstream>


//Each line is  formatted as IIIIIIIIIIIIIIIIIIIIIIIII_SSSSSSSSSSSSSSS_PPPPPP, ending with a game named END

// Loads game catalog from a text file
bool GameCatalog::load(std::string filename) {
	std::ifstream file(filename);
	if (!file) {
		return false;
	}

	games.clear();
	// The seller and price are read from the RIGHT end of the line, so the file can be read
	// whether the game name field is 25 (front end) or 26 (back end) characters wide.
	const size_t tailWidth = 1 + Format::USERNAME_WIDTH + 1 + Format::PRICE_WIDTH;
	std::string line;
	while (std::getline(file, line)) {
		if (!line.empty() && line.back() == '\r') {
			line.pop_back();
		}
		// markes the end of the catalog entries
		if (Format::trim(line) == "END") {
			break;
		}
		// confirming the line is long enough to contain a name, seller and price
		if (line.size() <= tailWidth) {
			continue;
		}
		size_t priceStart = line.size() - Format::PRICE_WIDTH;
		size_t sellerStart = priceStart - 1 - Format::USERNAME_WIDTH;
		std::string name = Format::trim(line.substr(0, sellerStart - 1));
		std::string seller = Format::trim(line.substr(sellerStart, Format::USERNAME_WIDTH));
		int price = 0;
		if (name.empty() || !Format::parseMoney(line.substr(priceStart, Format::PRICE_WIDTH), price)) {
			continue;
		}
		games.emplace_back(name, seller, price, true);
	}
	return true;
}

// Finds and returns a pointer to a game listing by its name
GameListing* GameCatalog::findGame(std::string name) {
	for (auto& game : games) {
		if (game.getName() == name) {
			return &game;
		}
	}
	return nullptr;
}

// checks if a game exists in the catalog
bool GameCatalog::exists(std::string name) const {
	for (const auto& game : games) {
		if (game.getName() == name) {
			return true;
		}
	}
	return false;
} 
// adds a new game to the catalog collection
void GameCatalog::addGame(const GameListing& game) {
	games.push_back(game);
}

// returns every listing in the catalog
const std::vector<GameListing>& GameCatalog::getGames() const {
	return games;
}
