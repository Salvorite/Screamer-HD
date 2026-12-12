#include "testing.h"

#include "core/gamedata.h"

#include <SDL3/SDL.h>

TEST_CASE("gamedata: missing directory is rejected") {
    CHECK(!scr::looks_like_game_dir(""));
    CHECK(!scr::looks_like_game_dir("Z:/definitely/not/here"));
}

// The tests below need the user's original files (never in the repo) and skip without them.
TEST_CASE("gamedata: original install is found") {
    auto dir = scr::find_game_dir();
    if (!dir) SKIP("original game data not present");
    CHECK(scr::looks_like_game_dir(*dir));
}

TEST_CASE("gamedata: case-insensitive file lookup") {
    auto dir = scr::find_game_dir();
    if (!dir) SKIP("original game data not present");
    auto p = scr::resolve_game_file(*dir, "gfx/menu.dat");
    REQUIRE(p.has_value());
    auto data = scr::read_file(*p);
    REQUIRE(data.has_value());
    CHECK(data->size() > 0);
    CHECK(!scr::resolve_game_file(*dir, "gfx/nope.dat").has_value());
}

// ---- install_search_dirs: a made-up home folder with the places installs are found in ----

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

namespace {

namespace fs = std::filesystem;

struct FakeHome {
    fs::path root;
    FakeHome() {
        root = fs::temp_directory_path() /
               ("screamer_gamedata_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
        fs::create_directories(root);
    }
    ~FakeHome() {
        std::error_code ec;
        fs::remove_all(root, ec);
    }
    // An install: GFX and DATA folders (the names as given, any case).
    fs::path install(const fs::path& rel, const char* gfx = "GFX", const char* data = "DATA") const {
        fs::create_directories(root / rel / gfx);
        fs::create_directories(root / rel / data);
        return root / rel;
    }
    void write(const fs::path& rel, const std::string& text) const {
        fs::create_directories((root / rel).parent_path());
        std::ofstream(root / rel) << text;
    }
};

ptrdiff_t index_of(const std::vector<std::string>& v, const fs::path& p) {
    const auto it = std::find(v.begin(), v.end(), p.lexically_normal().string());
    return it == v.end() ? -1 : it - v.begin();
}

} // namespace

TEST_CASE("gamedata: install search - Steam libraries, Wine prefixes, games folders") {
    FakeHome h;
    const fs::path gog = h.install("Faugus/screamer/drive_c/GOG Games/Screamer");
    const fs::path dos = h.install("Games/screamer-dos/drive_c/SCREAMER", "gfx", "data");  // (a Lutris prefix)
    const fs::path heroic = h.install("Games/Heroic/Screamer");
    const fs::path steam = h.install("SteamLib2/steamapps/common/Screamer/SCREAMER");  // (one folder down)
    h.write(".local/share/Steam/steamapps/libraryfolders.vdf",
            "\"libraryfolders\"\n{\n\t\"0\"\n\t{\n\t\t\"path\"\t\t\"" + (h.root / ".local/share/Steam").string() +
                "\"\n\t}\n\t\"1\"\n\t{\n\t\t\"path\"\t\t\"" + (h.root / "SteamLib2").string() + "\"\n\t}\n}\n");
    h.install("Games/Other Game/drive_c/GOG Games/Not It");  // (no "screamer" in the name: not looked at)
    fs::create_directories(h.root / ".local/share/Steam/steamapps/common/Palworld");

    const std::vector<std::string> dirs = scr::install_search_dirs(h.root.string());
    const ptrdiff_t i_steam = index_of(dirs, steam), i_gog = index_of(dirs, gog), i_dos = index_of(dirs, dos),
                    i_heroic = index_of(dirs, heroic);
    CHECK(i_steam >= 0);
    CHECK(i_gog >= 0);
    CHECK(i_dos >= 0);
    CHECK(i_heroic >= 0);
    CHECK(i_steam < i_gog);  // (Steam, then Wine prefixes, then games folders)
    CHECK(i_gog < i_heroic);
    for (const fs::path& p : {steam, gog, dos, heroic}) CHECK(scr::looks_like_game_dir(p.string()));
    CHECK(index_of(dirs, h.root / "Games/Other Game/drive_c/GOG Games/Not It") < 0);
    CHECK(index_of(dirs, h.root / ".local/share/Steam/steamapps/common/Palworld") < 0);
    // every folder once
    std::vector<std::string> sorted = dirs;
    std::sort(sorted.begin(), sorted.end());
    CHECK(std::adjacent_find(sorted.begin(), sorted.end()) == sorted.end());
}

TEST_CASE("gamedata: install search - the picked folder and XDG_DATA_HOME come first") {
    FakeHome h;
    const fs::path picked = h.install("somewhere/My Screamer");
    const fs::path ours = h.install("xdg/ScreamerHD/SCREAMER");
    const fs::path gog = h.install(".wine/drive_c/GOG Games/Screamer");
    h.write("xdg/ScreamerHD/GAMEDIR.TXT", picked.string() + "\n");
    const std::vector<std::string> dirs = scr::install_search_dirs(h.root.string(), (h.root / "xdg").string());
    REQUIRE(dirs.size() >= 3);
    CHECK(index_of(dirs, picked) == 0);
    CHECK(index_of(dirs, ours) == 1);
    CHECK(index_of(dirs, gog) > 1);
    // without XDG_DATA_HOME: ~/.local/share/ScreamerHD
    FakeHome h2;
    const fs::path ours2 = h2.install(".local/share/ScreamerHD/SCREAMER");
    CHECK(index_of(scr::install_search_dirs(h2.root.string()), ours2) == 0);
}

TEST_CASE("gamedata: install search - nothing there, no home") {
    FakeHome h;
    CHECK(scr::install_search_dirs(h.root.string()).empty());
    CHECK(scr::install_search_dirs("").empty());
}

#ifndef _WIN32
TEST_CASE("gamedata: beside the program - for an AppImage, beside the .AppImage file") {
    const char* base_c = SDL_GetBasePath();
    REQUIRE(base_c != nullptr);
    const std::string base = base_c;
    SDL_Environment* env = SDL_GetEnvironment();
    REQUIRE(SDL_getenv("APPIMAGE") == nullptr);
    CHECK(scr::program_dir() == base);
    // the program inside the AppImage's mount (APPDIR, e.g. /tmp/.mount_Screa1b2c3/usr/bin/screamer)
    const std::string mount = fs::path(base).parent_path().parent_path().string();
    SDL_SetEnvironmentVariable(env, "APPIMAGE", "/home/someone/Applications/ScreamerHD-x86_64.AppImage", true);
    SDL_SetEnvironmentVariable(env, "APPDIR", mount.c_str(), true);
    CHECK(scr::program_dir() == "/home/someone/Applications/");
    // the variables passed on by another AppImage that started this program: its own folder
    SDL_SetEnvironmentVariable(env, "APPDIR", "/tmp/.mount_Other1", true);
    CHECK(scr::program_dir() == base);
    SDL_UnsetEnvironmentVariable(env, "APPIMAGE");
    SDL_UnsetEnvironmentVariable(env, "APPDIR");
}
#endif
