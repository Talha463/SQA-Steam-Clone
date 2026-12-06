#!/bin/bash
# =============================================================================
# make_handins.sh - builds the front end, runs the weekly script and gathers
# Phase 6 hand-in items 1-4 into Phase6/handins/ :
#
#   1_source_code/Phase6_source.zip    front end (.cpp/.h), back end (.py), daily/weekly
#                                      scripts, build script, starting data and sessions
#   2_daily_session_inputs/            transaction session inputs for one Daily run (day 1)
#   3_merged_transactions/             Merged Daily Transaction File from that same run
#   4_master_files_after_each_day/dayN/  accounts, available games and games collection
#                                      files written by each of the five Daily runs
#
# Usage:  ./make_handins.sh      (run from anywhere)
# =============================================================================

PHASE6="$(cd "$(dirname "$0")" && pwd)"
cd "$PHASE6" || exit 1

./build.sh || exit 1
./weekly.sh || exit 1

HANDINS=handins
DAILY_DAY=day1     # the Daily run used for hand-ins 2 and 3
rm -rf "$HANDINS"
mkdir -p "$HANDINS/1_source_code" "$HANDINS/2_daily_session_inputs" \
         "$HANDINS/3_merged_transactions" "$HANDINS/4_master_files_after_each_day"

# (1) Source code of the front end, back end and the scripts
zip -q -r "$HANDINS/1_source_code/Phase6_source.zip" \
    README.md build.sh daily.sh weekly.sh make_handins.sh \
    frontend/src frontend/CMakeLists.txt \
    backend/*.py backend/tests/*.py \
    data sessions \
    -x '*/__pycache__/*' '*.DS_Store'
echo "(1) $HANDINS/1_source_code/Phase6_source.zip"

# (2) Transaction session inputs for one Daily run
cp "output/$DAILY_DAY/inputs/"*.txt "$HANDINS/2_daily_session_inputs/"
echo "(2) $HANDINS/2_daily_session_inputs/ ($DAILY_DAY sessions)"

# (3) Merged Daily Transaction File from that same Daily run
cp "output/$DAILY_DAY/merged_transactions.atf" "$HANDINS/3_merged_transactions/"
echo "(3) $HANDINS/3_merged_transactions/merged_transactions.atf ($DAILY_DAY)"

# (4) New master files after each of the five Daily runs
for day_dir in output/day*; do
    day=$(basename "$day_dir")
    mkdir -p "$HANDINS/4_master_files_after_each_day/$day"
    cp "$day_dir/currentaccounts.txt" "$day_dir/availablegames.txt" "$day_dir/gamescollection.txt" \
       "$HANDINS/4_master_files_after_each_day/$day/"
done
echo "(4) $HANDINS/4_master_files_after_each_day/day1 ... day5"
