cmake_minimum_required(VERSION 3.24)
project(ScreamerHD VERSION 1.1.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
# Linux: the programs find libopl3.so beside themselves ($ORIGIN), so build/<preset>/bin can be
# moved or copied as a whole.
set(CMAKE_BUILD_RPATH_USE_ORIGIN ON)

option(SCREAMER_BUILD_TESTS "Build the test suite" ON)

# The desktop's name for the game on Linux: the desktop file, icon and AppStream data in
# packaging/linux, and the window's app_id / WM_CLASS (src/main.cpp).
set(SCREAMER_APP_ID "io.github.adelpha.ScreamerHD")

# Where the user's original game files live (never committed).
set(SCREAMER_DATA_DIR "${CMAKE_SOURCE_DIR}/SCREAMER" CACHE PATH "Path to the original Screamer install")

# Release packages (tools\package.ps1, preset "dist"; on Linux tools/appimage.py, preset
# "linux-dist"): the C/C++ runtime linked into each binary (no Visual C++ redistributable
# needed; on Linux, no newer libstdc++ than the system's), the game as a Windows-subsystem
# program (no console window), and no build machine's game path compiled in.
option(SCREAMER_DIST "Build for a release package" OFF)
if(SCREAMER_DIST AND MSVC)
  set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
elseif(SCREAMER_DIST)
  # no build machine's paths in the binaries (source file names in assertions), SDL3's included
  string(APPEND CMAKE_C_FLAGS " -ffile-prefix-map=${CMAKE_SOURCE_DIR}/=")
  string(APPEND CMAKE_CXX_FLAGS " -ffile-prefix-map=${CMAKE_SOURCE_DIR}/=")
  # libGL.so.1, which every system with OpenGL has (GLVND's libOpenGL.so.0 is a package of its
  # own on Debian and Ubuntu, not always installed)
  set(OpenGL_GL_PREFERENCE LEGACY)
endif()

include(cmake/Dependencies.cmake)

if(MSVC)
  add_compile_options(/W4 /permissive- /utf-8 /MP)
  add_compile_definitions(_CRT_SECURE_NO_WARNINGS)
else()
  # -ffp-contract=off: no fused multiply-adds, as MSVC (/fp:precise) builds them. GCC ignores
  # "#pragma STDC FP_CONTRACT OFF" and fuses by default in gnu++ mode whenever the target has FMA
  # (-march=x86-64-v3, -march=native), which would change the picture and the physics.
  add_compile_options(-Wall -Wextra -ffp-contract=off)
  # Flags that let the compiler change floating-point results (reordered sums, no NaNs): replays,
  # recorded as inputs only, would then play out differently from other builds.
  foreach(flags IN ITEMS CMAKE_C_FLAGS CMAKE_CXX_FLAGS CMAKE_CXX_FLAGS_${CMAKE_BUILD_TYPE})
    if("${${flags}}" MATCHES "-Ofast|-ffast-math|-funsafe-math-optimizations|-fassociative-math|-ffinite-math-only")
      message(WARNING "${flags} has '${CMAKE_MATCH_0}': the game's results (replays, ghosts) will differ from other builds")
    endif()
  endforeach()
  if(SCREAMER_DIST)
    # (for our programs, not SDL3 or Nuked-OPL3, which are C and made above)
    add_link_options(-static-libstdc++ -static-libgcc)
  endif()
endif()

add_subdirectory(src)
if(UNIX AND NOT APPLE)
  include(cmake/InstallLinux.cmake)
endif()

if(SCREAMER_BUILD_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
