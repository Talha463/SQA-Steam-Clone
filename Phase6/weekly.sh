#!/bin/bash
# =============================================================================
# weekly.sh - simulates five days of operation by running daily.sh five times.
#
#   Day 1 reads the starting master files in data/initial/.
#   Day N (N > 1) reads the NEW master files written by day N-1.
#   Each day runs its own set of transaction sessions: sessions/dayN/session*.txt
#
#   Results for each day go to output/dayN/ :
#       inputs/                  copy of the session inputs that were run
#       transactions/sessionK.atf  Daily Transaction File from each Front End run
#       logs/sessionK.out        Front End terminal output for each session
#       merged_transactions.atf  Merged Daily Transaction File
#       backend.log              Back End error messages (if any)
#       currentaccounts.txt, availablegames.txt, gamescollection.txt   NEW master files
#
# Usage:
#   ./weekly.sh            run all five days from scripted sessions
#   ./weekly.sh -i 3       same, but day 3 also gets one interactive (keyboard) session
# =============================================================================

PHASE6="$(cd "$(dirname "$0")" && pwd)"
cd "$PHASE6" || exit 1

INTERACTIVE_DAY=0
if [ "$1" = "-i" ]; then
    INTERACTIVE_DAY="$2"
fi

DAYS=5
START=data/initial
OUTPUT=output

rm -rf "$OUTPUT"
mkdir -p "$OUTPUT"

previous="$START"
for day in $(seq 1 $DAYS); do
    echo
    echo "################ DAY $day ################"
    flag=""
    [ "$day" = "$INTERACTIVE_DAY" ] && flag="-i"
    ./daily.sh $flag "sessions/day$day" "$previous" "$OUTPUT/day$day" || {
        echo "ERROR: day $day failed; stopping the weekly run."
        exit 1
    }
    previous="$OUTPUT/day$day"     # tomorrow starts from today's new master files
done

echo
echo "Weekly run complete: results are in Phase6/$OUTPUT/day1 ... day$DAYS"
