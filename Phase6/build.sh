#!/bin/bash
# =============================================================================
# build.sh - compiles the Phase 6 front end (frontend/src) into frontend/steam_clone
# (Windows/Git Bash adds .exe automatically).
# Usage:  ./build.sh        (run from anywhere)
# =============================================================================
cd "$(dirname "$0")/frontend" || exit 1

g++ -std=c++17 -Wall -Wextra -O2 src/*.cpp -o steam_clone \
    && echo "Build OK -> Phase6/frontend/steam_clone" \
    || { echo "Build FAILED"; exit 1; }
