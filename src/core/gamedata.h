#pragma once
// Locating and reading the user's original game files. These are never
// shipped with the project: the user points us at their own install.

#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace scr {

// Resolution order: explicit path (e.g. --data), $SCREAMER_DATA, compiled-in
// default (CMake SCREAMER_DATA_DIR; none in release packages), a SCREAMER folder next
// to the program, the program's own folder; then, except on Windows, the places of
// install_search_dirs($HOME, $XDG_DATA_HOME). Returns the first directory that looks
// like a Screamer install (contains GFX/ and DATA/), or nullopt.
std::optional<std::string> find_game_dir(const std::string& explicit_path = {});

// The folder chosen in the folder picker of a first start without the game (not Windows):
// one line in this file in the save folder ($XDG_DATA_HOME/ScreamerHD/, SDL_GetPrefPath).
constexpr const char* kGameDirFile = "GAMEDIR.TXT";

// Where else an install may be, best first (existing folders only, each still to be checked
// with looks_like_game_dir): the folder remembered in kGameDirFile and a SCREAMER folder in
// <xdg_data_home or home/.local/share>/ScreamerHD; folders with "screamer" in their name in
// Steam's libraries (native and Flatpak Steam, libraryfolders.vdf), in the GOG Games folder or
// on drive C: of Wine prefixes (~/.wine, Faugus, Heroic, Lutris, Bottles; a DOS install in
// C:\SCREAMER), and in ~/Games, ~/Games/Heroic and ~/GOG Games; with each such folder, its
// subfolders. No folder is searched deeper than that.
std::vector<std::string> install_search_dirs(const std::string& home, const std::string& xdg_data_home = {});

// True if dir contains the core subfolders of a Screamer install.
bool looks_like_game_dir(const std::string& dir);

// The folder "beside the program", ending in a separator: the program's own (SDL_GetBasePath),
// or for an AppImage the folder the .AppImage file is in ($APPIMAGE), since the program itself
// runs from a read-only mount that is made afresh at every start.
std::string program_dir();

// A folder of ours by name ("textures", "textures_original"): beside the program, as the
// Windows package has them. Except on Windows, where that folder is not ours (an installed
// program in /usr/bin, an AppImage, Flatpak), $XDG_DATA_HOME/ScreamerHD/<name> instead: for
// reading, when there is none beside the program; for writing, when the program's folder
// cannot be written to.
std::string program_data_dir(const std::string& name, bool for_writing);

// Case-insensitive lookup of a relative path such as "GFX/MENU.DAT" under dir.
// Returns the real on-disk path, or nullopt if absent.
std::optional<std::string> resolve_game_file(const std::string& dir, const std::string& relative);

// Reads a whole file. Returns nullopt on failure.
std::optional<std::vector<uint8_t>> read_file(const std::string& path);

} // namespace scr
