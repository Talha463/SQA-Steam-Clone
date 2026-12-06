#include "UserAccounts.h"
#include "Format.h"
#include <fstream>


//Each line is UUUUUUUUUUUUUUU_TT_CCCCCCCCC, ending with a user named END.
bool UserAccounts::load(std::string filename) {
	std::ifstream file(filename);
	if (!file) {
		return false;
	}

	users.clear();
	std::string line;
	while (std::getline(file, line)) {
		if (!line.empty() && line.back() == '\r') {
			line.pop_back();
		}
		std::string username = Format::trim(line.substr(0, Format::USERNAME_WIDTH));
		if (Format::trim(line) == "END") {
			break;
		}
		if (line.size() < 28) {
			continue;	//Skip malformed lines.
		}

		Permissions permissions;
		int credit = 0;
		if (!User::parseType(line.substr(16, Format::TYPE_WIDTH), permissions)
			|| !Format::parseMoney(line.substr(19, Format::CREDIT_WIDTH), credit)) {
			continue;
		}
		addUser(username, permissions, credit);
	}
	return true;
}
// Finds and returns a pointer to a user by their username.
User* UserAccounts::findUser(std::string username) const {
	for (const auto& user : users) {
		if (user->getUsername() == username) {
			return user.get();
		}
	}
	return nullptr;
}
// Checks if a user with the specific username exists
bool UserAccounts::exists(std::string username) const {
	return (findUser(username) != nullptr);
}
// adds a new user account to the collection with specified permissions and credits
User* UserAccounts::addUser(std::string username, Permissions permissions, int credit) {
	users.push_back(std::make_unique<User>(username, permissions, credit));
	return users.back().get();
}

// Loads the games collection file and adds each owned game to its owner's collection
bool UserAccounts::loadCollection(std::string filename) {
	std::ifstream file(filename);
	if (!file) {
		return false;
	}

	//Each line is GAMENAME_OOOOOOOOOOOOOOO (game name, then the 15 character owner), as the
	//back end writes it. The owner is read from the RIGHT so the name width does not matter.
	std::string line;
	while (std::getline(file, line)) {
		if (!line.empty() && line.back() == '\r') {
			line.pop_back();
		}
		if (Format::trim(line) == "END") {
			break;
		}
		if (line.size() <= static_cast<size_t>(Format::USERNAME_WIDTH) + 1) {
			continue;	//Skip malformed lines.
		}
		size_t ownerStart = line.size() - Format::USERNAME_WIDTH;
		std::string owner = Format::trim(line.substr(ownerStart));
		std::string game = Format::trim(line.substr(0, ownerStart - 1));
		User* user = findUser(owner);
		if (user != nullptr && !game.empty() && !user->ownsGame(game)) {
			user->addGameToCollection(game);
		}
	}
	return true;
}

// returns every user account
const std::vector<std::unique_ptr<User>>& UserAccounts::getUsers() const {
	return users;
}
