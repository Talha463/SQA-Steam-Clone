#!/bin/bash
# =============================================================================
# daily.sh - runs ONE day of the Digital Games Distribution System.
#
#   1. Runs the Front End once for every transaction session in <sessions_dir>
#      (session1.txt, session2.txt, ...). Each run reads the OLD master files and
#      writes its own Daily Transaction File: <new_dir>/transactions/sessionN.atf
#   2. Concatenates those files into the Merged Daily Transaction File:
#      <new_dir>/merged_transactions.atf
#   3. Runs the Back End on the merged file, which reads the OLD master files and
#      writes the NEW master files into <new_dir>.
#
# Usage:
#   ./daily.sh [-i] <sessions_dir> <old_files_dir> <new_files_dir>
#
#   <sessions_dir>   folder of session*.txt files (the keyboard input for each session)
#   <old_files_dir>  folder holding currentaccounts.txt, availablegames.txt, gamescollection.txt
#   <new_files_dir>  folder to create; the new master files and all logs are written here
#   -i               after the scripted sessions, also run one INTERACTIVE session where the
#                    transactions are typed at the keyboard (end it with logout, then Ctrl-D)
#
# Example:  ./daily.sh sessions/day1 data/initial output/day1
# =============================================================================

PHASE6="$(cd "$(dirname "$0")" && pwd)"

INTERACTIVE=0
if [ "$1" = "-i" ]; then
    INTERACTIVE=1
    shift
fi
if [ $# -ne 3 ]; then
    echo "Usage: $0 [-i] <sessions_dir> <old_files_dir> <new_files_dir>"
    exit 1
fi
SESSIONS="$1"
OLD="$2"
NEW="$3"

ACCOUNTS=currentaccounts.txt
GAMES=availablegames.txt
COLLECTION=gamescollection.txt

# --- Find the two programs -----------------------------------------------------
FRONT_END=""
for candidate in "$PHASE6/frontend/steam_clone.exe" "$PHASE6/frontend/steam_clone"; do
    [ -x "$candidate" ] && FRONT_END="$candidate" && break
done
if [ -z "$FRONT_END" ]; then
    echo "ERROR: front end not built. Run ./build.sh first."
    exit 1
fi
PYTHON=""
for candidate in python3 python; do
    if command -v "$candidate" > /dev/null 2>&1 && "$candidate" -c "import sys; sys.exit(sys.version_info < (3, 6))" 2> /dev/null; then
        PYTHON="$candidate"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    echo "ERROR: Python 3 not found (tried python3 and python)."
    exit 1
fi
BACK_END="$PHASE6/backend/main.py"

# --- Check the inputs ----------------------------------------------------------
for needed in "$OLD/$ACCOUNTS" "$OLD/$GAMES" "$OLD/$COLLECTION"; do
    if [ ! -f "$needed" ]; then
        echo "ERROR: old master file '$needed' not found."
        exit 1
    fi
done
if [ ! -d "$SESSIONS" ]; then
    echo "ERROR: sessions folder '$SESSIONS' not found."
    exit 1
fi
if [ "$(cd "$OLD" && pwd)" = "$(mkdir -p "$NEW" && cd "$NEW" && pwd)" ]; then
    echo "ERROR: the old and new files folders must be different."
    exit 1
fi

# Start the day with a clean output folder
rm -rf "$NEW/transactions" "$NEW/logs" "$NEW/inputs"
rm -f "$NEW/merged_transactions.atf" "$NEW/backend.log" "$NEW/$ACCOUNTS" "$NEW/$GAMES" "$NEW/$COLLECTION"
mkdir -p "$NEW/transactions" "$NEW/logs" "$NEW/inputs"

echo "=== Daily run: sessions from $SESSIONS, old files from $OLD, new files to $NEW"

# --- Step 1: one Front End run per transaction session ----------------------------
count=0
RUN_ORDER=()    # transaction files in the order the sessions ran
for session in "$SESSIONS"/session*.txt; do
    [ -f "$session" ] || continue
    name=$(basename "$session" .txt)
    cp "$session" "$NEW/inputs/"
    # The Front End APPENDS to its transaction file at logout, so start with none.
    rm -f "$NEW/transactions/$name.atf"
    "$FRONT_END" "$OLD/$ACCOUNTS" "$OLD/$GAMES" "$OLD/$COLLECTION" "$NEW/transactions/$name.atf" \
        < "$session" > "$NEW/logs/$name.out" 2>&1
    touch "$NEW/transactions/$name.atf"   # a session with no logout writes nothing
    RUN_ORDER+=("$NEW/transactions/$name.atf")
    echo "  front end: $name -> $(wc -l < "$NEW/transactions/$name.atf" | tr -d ' ') transaction line(s)"
    count=$((count + 1))
done

if [ "$INTERACTIVE" -eq 1 ]; then
    count=$((count + 1))
    name="session$count-interactive"
    echo "  front end: $name - type your transactions (login, ..., logout), then press Ctrl-D"
    "$FRONT_END" "$OLD/$ACCOUNTS" "$OLD/$GAMES" "$OLD/$COLLECTION" "$NEW/transactions/$name.atf" \
        | tee "$NEW/logs/$name.out"
    touch "$NEW/transactions/$name.atf"
    RUN_ORDER+=("$NEW/transactions/$name.atf")
    echo "  front end: $name -> $(wc -l < "$NEW/transactions/$name.atf" | tr -d ' ') transaction line(s)"
fi

if [ "$count" -eq 0 ]; then
    echo "ERROR: no session*.txt files in '$SESSIONS' (use -i for an interactive session)."
    exit 1
fi

# --- Step 2: concatenate the Daily Transaction Files ----------------------------
# Sessions are merged in the order they were run (session1, session2, ...).
: > "$NEW/merged_transactions.atf"
for atf in "${RUN_ORDER[@]}"; do
    cat "$atf" >> "$NEW/merged_transactions.atf"
done
echo "  merged:    $(wc -l < "$NEW/merged_transactions.atf" | tr -d ' ') line(s) -> $NEW/merged_transactions.atf"

# --- Step 3: Back End on the merged file -------------------------------------
"$PYTHON" "$BACK_END" "$NEW/merged_transactions.atf" \
    "$OLD/$ACCOUNTS" "$OLD/$GAMES" "$OLD/$COLLECTION" \
    "$NEW/$ACCOUNTS" "$NEW/$GAMES" "$NEW/$COLLECTION" > "$NEW/backend.log" 2>&1
status=$?
if [ -s "$NEW/backend.log" ]; then
    sed 's/^/  back end:  /' "$NEW/backend.log"
fi
if [ $status -ne 0 ]; then
    echo "ERROR: back end failed (exit code $status). See $NEW/backend.log"
    exit $status
fi
echo "  back end:  new master files written to $NEW/"
echo "=== Daily run complete"
