#include "core/gamedata.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iterator>
#ifndef _WIN32
#include <unistd.h>
#endif

namespace fs = std::filesystem;

namespace scr {
namespace {

bool iequals(const std::string& a, const std::string& b) {
    return a.size() == b.size() &&
           std::equal(a.begin(), a.end(), b.begin(), [](char x, char y) {
               return std::tolower(static_cast<unsigned char>(x)) == std::tolower(static_cast<unsigned char>(y));
           });
}

std::optional<fs::path> find_child_ci(const fs::path& dir, const std::string& name) {
    std::error_code ec;
    if (!fs::is_directory(dir, ec)) return std::nullopt;
    for (const auto& e : fs::directory_iterator(dir, ec)) {
        if (iequals(e.path().filename().string(), name)) return e.path();
    }
    return std::nullopt;
}

// The folders in dir, sorted by name (none if dir cannot be read).
std::vector<fs::path> subdirs(const fs::path& dir) {
    std::vector<fs::path> out;
    std::error_code ec;
    fs::directory_iterator it(dir, fs::directory_options::skip_permission_denied, ec);
    for (; !ec && it != fs::directory_iterator(); it.increment(ec)) {
        std::error_code e2;
        if (it->is_directory(e2)) out.push_back(it->path());
    }
    std::sort(out.begin(), out.end());
    return out;
}

bool contains_ci(const std::string& s, const std::string& what) {
    std::string a = s;
    for (char& c : a) c = char(std::tolower(static_cast<unsigned char>(c)));
    return a.find(what) != std::string::npos;
}

// The "path" values of Steam's libraryfolders.vdf (each a library with a steamapps folder).
std::vector<fs::path> steam_library_paths(const fs::path& vdf) {
    std::vector<fs::path> out;
    std::ifstream f(vdf);
    if (!f) return out;
    const std::string text((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    const std::string key = "\"path\"";
    for (size_t at = text.find(key); at != std::string::npos; at = text.find(key, at + key.size())) {
        size_t i = at + key.size();
        while (i < text.size() && std::isspace(static_cast<unsigned char>(text[i]))) ++i;
        if (i >= text.size() || text[i] != '"') continue;
        std::string value;
        for (++i; i < text.size() && text[i] != '"'; ++i) {
            if (text[i] == '\\' && i + 1 < text.size()) ++i;  // (\\ and \" escaped)
            value += text[i];
        }
        if (!value.empty()) out.emplace_back(value);
    }
    return out;
}

} // namespace

std::vector<std::string> install_search_dirs(const std::string& home_dir, const std::string& xdg_data_home) {
    std::vector<std::string> out;
    std::vector<fs::path> seen;  // (canonical: ~/.steam/steam is often a link to ~/.local/share/Steam)
    const auto add = [&](const fs::path& p) {
        std::error_code ec;
        if (!fs::is_directory(p, ec)) return;
        const fs::path c = fs::weakly_canonical(p, ec);
        const fs::path key = ec ? p : c;
        if (std::find(seen.begin(), seen.end(), key) != seen.end()) return;
        seen.push_back(key);
        out.push_back(p.lexically_normal().string());
    };
    // The folders in dir with "screamer" in their name, and the folders in those.
    const auto scan = [&](const fs::path& dir) {
        for (const fs::path& d : subdirs(dir)) {
            if (!contains_ci(d.filename().string(), "screamer")) continue;
            add(d);
            for (const fs::path& sub : subdirs(d)) add(sub);
        }
    };
    if (home_dir.empty()) return out;
    const fs::path home(home_dir);
    const fs::path data = xdg_data_home.empty() ? home / ".local" / "share" : fs::path(xdg_data_home);

    // ours: the folder picked once, a SCREAMER folder in the save folder
    if (std::ifstream f(data / "ScreamerHD" / kGameDirFile); f) {
        std::string line;
        std::getline(f, line);
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' || line.back() == ' ')) line.pop_back();
        if (!line.empty()) add(fs::path(line));
    }
    add(data / "ScreamerHD" / "SCREAMER");

    // Steam (native, the old ~/.steam links, Flatpak, Snap) and its other libraries
    std::vector<fs::path> libraries;
    for (const fs::path& root : {data / "Steam", home / ".local" / "share" / "Steam", home / ".steam" / "steam",
                                 home / ".steam" / "root", home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam",
                                 home / "snap" / "steam" / "common" / ".local" / "share" / "Steam"}) {
        libraries.push_back(root);
        for (const fs::path& vdf : {root / "steamapps" / "libraryfolders.vdf", root / "config" / "libraryfolders.vdf"})
            for (const fs::path& lib : steam_library_paths(vdf)) libraries.push_back(lib);
    }
    std::vector<fs::path> scanned;
    for (const fs::path& lib : libraries) {
        std::error_code ec;
        const fs::path common = lib / "steamapps" / "common";
        if (!fs::is_directory(common, ec)) continue;
        const fs::path c = fs::weakly_canonical(common, ec);
        if (std::find(scanned.begin(), scanned.end(), c) != scanned.end()) continue;
        scanned.push_back(c);
        scan(common);
    }

    // Wine prefixes: the GOG release (C:\GOG Games\Screamer), GOG Galaxy's folder, a DOS install
    std::vector<fs::path> prefixes{home / ".wine"};
    for (const fs::path& parent : {home / "Faugus", home / "Games", home / "Games" / "Heroic" / "Prefixes",
                                   home / "Games" / "Heroic" / "Prefixes" / "default", data / "bottles" / "bottles",
                                   home / ".var" / "app" / "com.usebottles.bottles" / "data" / "bottles" / "bottles",
                                   data / "lutris" / "prefixes"})
        for (const fs::path& p : subdirs(parent)) prefixes.push_back(p);
    for (const fs::path& prefix : prefixes) {
        const fs::path c = prefix / "drive_c";
        std::error_code ec;
        if (!fs::is_directory(c, ec)) continue;
        scan(c / "GOG Games");
        scan(c / "Program Files (x86)" / "GOG Galaxy" / "Games");
        scan(c);
    }

    // games folders: Heroic's own installs, Lutris's, minigalaxy's, anything put there by hand
    scan(home / "Games" / "Heroic");
    scan(home / "Games");
    scan(home / "GOG Games");
    return out;
}

bool looks_like_game_dir(const std::string& dir) {
    if (dir.empty()) return false;
    return find_child_ci(dir, "GFX").has_value() && find_child_ci(dir, "DATA").has_value();
}

std::optional<std::string> find_game_dir(const std::string& explicit_path) {
    std::vector<std::string> candidates;
    if (!explicit_path.empty()) candidates.push_back(explicit_path);
    if (const char* env = SDL_getenv("SCREAMER_DATA"); env && *env) candidates.emplace_back(env);
    candidates.emplace_back(SCREAMER_DEFAULT_DATA_DIR);
    if (const std::string base = program_dir(); !base.empty()) {
        candidates.push_back(base + "SCREAMER");  // a SCREAMER folder next to the program
        candidates.push_back(base);               // the program in the game's own folder
    }

#ifndef _WIN32
    if (const char* home = SDL_getenv("HOME"); home && *home) {
        const char* xdg = SDL_getenv("XDG_DATA_HOME");
        for (std::string& d : install_search_dirs(home, xdg ? xdg : "")) candidates.push_back(std::move(d));
    }
#endif

    for (const auto& c : candidates) {
        if (looks_like_game_dir(c)) return fs::path(c).lexically_normal().string();
    }
    return std::nullopt;
}

std::string program_dir() {
    const char* base = SDL_GetBasePath();
    std::string dir = base ? base : "";
#ifndef _WIN32
    // (only when this program is the AppImage's: $APPIMAGE is passed on to whatever it starts)
    const char* appimage = SDL_getenv("APPIMAGE");
    const char* appdir = SDL_getenv("APPDIR");
    if (appimage && *appimage && appdir && *appdir) {
        std::string mount = appdir;
        if (mount.back() != '/') mount += '/';
        if (dir.compare(0, mount.size(), mount) == 0) {
            const fs::path file = fs::path(appimage).lexically_normal();
            dir = file.has_parent_path() ? file.parent_path().string() + "/" : std::string();
        }
    }
#endif
    return dir;
}

std::string program_data_dir(const std::string& name, bool for_writing) {
    const std::string base = program_dir();
    const std::string beside = base + name;
#ifndef _WIN32
    std::error_code ec;
    const bool use_beside = for_writing ? (!base.empty() && access(base.c_str(), W_OK) == 0) : fs::exists(beside, ec);
    if (!use_beside) {
        const char* xdg = SDL_getenv("XDG_DATA_HOME");
        const char* home = SDL_getenv("HOME");
        const fs::path data = xdg && *xdg ? fs::path(xdg) : home && *home ? fs::path(home) / ".local" / "share" : fs::path();
        if (!data.empty()) return (data / "ScreamerHD" / name).string();
    }
#else
    (void)for_writing;
#endif
    return beside;
}

std::optional<std::string> resolve_game_file(const std::string& dir, const std::string& relative) {
    fs::path cur(dir);
    for (const auto& part : fs::path(relative)) {
        const std::string s = part.string();
        if (s.empty() || s == "/" || s == "\\") continue;
        auto next = find_child_ci(cur, s);
        if (!next) return std::nullopt;
        cur = *next;
    }
    std::error_code ec;
    if (!fs::is_regular_file(cur, ec)) return std::nullopt;
    return cur.string();
}

std::optional<std::vector<uint8_t>> read_file(const std::string& path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    if (!f) return std::nullopt;
    const std::streamsize size = f.tellg();
    if (size < 0) return std::nullopt;
    std::vector<uint8_t> data(static_cast<size_t>(size));
    f.seekg(0);
    if (size > 0 && !f.read(reinterpret_cast<char*>(data.data()), size)) return std::nullopt;
    return data;
}

} // namespace scr
