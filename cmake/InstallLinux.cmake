# Linux: what `cmake --install` puts under the prefix (/usr for packages): the game and texextract,
# their own libraries in lib/screamer-hd (libopl3.so, and SDL3 when it was built here), the
# desktop file, icons and AppStream data, the README, and the third-party licences with the
# LGPL source of libopl3.so. tools/appimage.py makes the AppImage from it. Nothing of the
# original game, and nothing of a player's (settings, replays, textures), is installed.

include(GNUInstallDirs)
set(_libdir ${CMAKE_INSTALL_LIBDIR}/screamer-hd)
set(_docdir ${CMAKE_INSTALL_DATADIR}/doc/screamer-hd)
set(_pkg ${PROJECT_SOURCE_DIR}/packaging)

file(RELATIVE_PATH _bin_to_lib /${CMAKE_INSTALL_BINDIR} /${_libdir})
set_target_properties(screamer texextract PROPERTIES INSTALL_RPATH "$ORIGIN/${_bin_to_lib}")
install(TARGETS screamer texextract RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(TARGETS nuked_opl3 LIBRARY DESTINATION ${_libdir})
if(NOT SDL3_FOUND)  # (built here from the pinned release: it goes with the game)
  install(TARGETS SDL3-shared LIBRARY DESTINATION ${_libdir} NAMELINK_SKIP)
  install(FILES ${sdl3_SOURCE_DIR}/LICENSE.txt DESTINATION ${_docdir}/LICENSES RENAME SDL3.txt)
endif()

# The desktop's entry, icon and AppStream data, all named after the app ID
install(FILES ${_pkg}/linux/${SCREAMER_APP_ID}.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/applications)
install(FILES ${_pkg}/linux/${SCREAMER_APP_ID}.metainfo.xml DESTINATION ${CMAKE_INSTALL_DATADIR}/metainfo)
foreach(size 16 22 24 32 48 64 128 256 512)
  install(FILES ${_pkg}/icons/screamer-hd-${size}.png
          DESTINATION ${CMAKE_INSTALL_DATADIR}/icons/hicolor/${size}x${size}/apps RENAME ${SCREAMER_APP_ID}.png)
endforeach()
install(FILES ${_pkg}/icons/screamer-hd.svg
        DESTINATION ${CMAKE_INSTALL_DATADIR}/icons/hicolor/scalable/apps RENAME ${SCREAMER_APP_ID}.svg)

# README and licences
install(FILES ${PROJECT_SOURCE_DIR}/README.md DESTINATION ${_docdir})
install(FILES ${nuked_opl3_SOURCE_DIR}/LICENSE DESTINATION ${_docdir}/LICENSES RENAME Nuked-OPL3-fast.txt)
install(FILES ${dr_libs_SOURCE_DIR}/LICENSE DESTINATION ${_docdir}/LICENSES RENAME dr_libs.txt)
install(FILES ${stb_SOURCE_DIR}/LICENSE DESTINATION ${_docdir}/LICENSES RENAME stb_vorbis.txt)
install(FILES ${_pkg}/icons/LICENSE-ionicons.txt DESTINATION ${_docdir}/LICENSES RENAME Ionicons.txt)

# LGPL-2.1: the source of the libopl3.so we ship, beside the licence
file(READ ${PROJECT_SOURCE_DIR}/cmake/Dependencies.cmake _deps_text)
string(REGEX MATCH "Nuked-OPL3-fast\\.git[ \t\r\n]+GIT_TAG[ \t]+([0-9a-f]+)" _match "${_deps_text}")
if(NOT CMAKE_MATCH_1)
  message(FATAL_ERROR "Nuked-OPL3-fast's commit not found in cmake/Dependencies.cmake")
endif()
file(CONFIGURE OUTPUT ${CMAKE_BINARY_DIR}/packaging/Nuked-OPL3-fast-README.txt CONTENT
"libopl3.so is built from Nuked-OPL3-fast (https://github.com/tgies/Nuked-OPL3-fast),
commit ${CMAKE_MATCH_1}, unmodified: these two files, compiled as a shared library. It is
licensed under the GNU LGPL 2.1 (see the licence file here). You may replace libopl3.so
(in ${_libdir}; in the AppImage, after --appimage-extract) with your own build of the same source.
" @ONLY)
install(FILES ${nuked_opl3_SOURCE_DIR}/opl3.c ${nuked_opl3_SOURCE_DIR}/opl3.h ${nuked_opl3_SOURCE_DIR}/LICENSE
        DESTINATION ${_docdir}/third_party/Nuked-OPL3-fast)
install(FILES ${CMAKE_BINARY_DIR}/packaging/Nuked-OPL3-fast-README.txt
        DESTINATION ${_docdir}/third_party/Nuked-OPL3-fast RENAME README.txt)
