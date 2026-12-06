# Phase 6 - Integrated Front End + Back End (Daily and Weekly scripts)

Run every command from a terminal (Git Bash on Windows, or any Linux/macOS shell) inside
the `Phase6` folder. Needs `g++` (C++17) and Python 3 (`python3` or `python`). Optional, for the
Back End unit tests: `pip install pytest`.

**Windows (Git Bash) setup.** If `./build.sh` prints only `Build FAILED` with no compiler error,
the MSYS2 `g++` is crashing at startup because Git Bash finds other DLLs before MSYS2's. Put the
MSYS2 compiler folder first on the PATH (adjust the path if MSYS2 is installed elsewhere):
```
export PATH="/c/msys64/ucrt64/bin:$PATH"
```
To keep this for every new Git Bash window, run
`echo 'export PATH="/c/msys64/ucrt64/bin:$PATH"' >> ~/.bashrc` once, on its own line.
Alternatively, run all commands from the MSYS2 UCRT64 terminal, which already has the correct PATH.

## Folder contents
| Item | Purpose |
|---|---|
| `frontend/src/` | Front End source (C++). Built into `frontend/steam_clone` by `build.sh` |
| `backend/` | Back End source (Python); `backend/tests/` holds its unit tests (pytest) |
| `data/initial/` | Starting master files: `currentaccounts.txt`, `availablegames.txt`, `gamescollection.txt` |
| `sessions/dayN/sessionK.txt` | Keyboard input for session K of day N (5 days, 3-4 sessions each) |
| `build.sh` | Compiles the Front End |
| `daily.sh` | Runs ONE day: Front End once per session, merge, Back End |
| `weekly.sh` | Runs `daily.sh` five times, each day starting from the previous day's new files |
| `make_handins.sh` | Build + weekly run + copies hand-in items 1-4 into `handins/` |
| `output/dayN/` | Results of the last weekly run (see below) |
| `handins/` | Hand-in items 1-4 |

## 1. Build the Front End
```
./build.sh
```
This creates `frontend/steam_clone` (`.exe` on Windows).

## 2. Run one day (Daily script)
```
./daily.sh <sessions_dir> <old_files_dir> <new_files_dir>
./daily.sh sessions/day1 data/initial output/day1          # example
./daily.sh -i sessions/day1 data/initial output/day1       # plus one session typed at the keyboard
```
1. The Front End runs once per `session*.txt` file (in order, at most 9 per day). Every
   session reads the **old** master files and writes its own Daily Transaction File to
   `<new>/transactions/sessionK.atf`. Its terminal output goes to `<new>/logs/sessionK.out`.
2. The session files are concatenated, in run order, into `<new>/merged_transactions.atf`.
3. The Back End reads the merged file and the old master files, and writes the **new**
   `currentaccounts.txt`, `availablegames.txt` and `gamescollection.txt` into `<new>`.
   Back End error messages are shown on screen and saved in `<new>/backend.log`.

With `-i`, after the scripted sessions you can type a session yourself (for example
`login`, `Admin01`, ..., `logout`), then press Ctrl-D (Ctrl-Z then Enter on Windows) to end it.

## 3. Run a week (Weekly script)
```
./weekly.sh           # five scripted days
./weekly.sh -i 3      # same, but day 3 also gets one interactive session
```
Day 1 uses `data/initial/`; day N uses `output/day(N-1)/`. Results go to `output/day1..day5/`.

## 4. Re-create the hand-ins
```
./make_handins.sh
```

## Running the programs by hand
Front End (input from the keyboard; the transaction file is appended at each `logout`):
```
frontend/steam_clone <accounts> <available games> <games collection> <transaction file>
```
Back End:
```
python3 backend/main.py <merged txns> <old accounts> <old games> <old collection> <new accounts> <new games> <new collection>
```
Back End unit tests: `cd backend && python3 -m pytest -q`

## Front End transactions
| Transaction | Who can use it | Notes |
|---|---|---|
| `login` / `logout` | Everyone | Logout writes the session's transactions and the end-of-session record |
| `create` | Admin | Prompts for username and type (admin, full-standard, buy-standard, sell-standard) |
| `delete` | Admin | Prompts for the username to remove |
| `sell` | Admin, full-standard, sell-standard | Prompts for game name and price |
| `buy` | Admin, full-standard, buy-standard | Prompts for game name and seller username |
| `refund` | Admin | Prompts for buyer, seller and amount |
| `addcredit` | Everyone | Admin is also asked for the target username |
| `search` | Everyone | Case-insensitive search of games and users |
| `help` | Everyone | Lists the transactions available to the current user |

## What the five days exercise
| Day | Sessions |
|---|---|
| 1 | Admin creates `Gamer01` and `Studio01` and adds credit to `BuyerOnly`; `SellerOnly` lists Celeste and Hollow Knight; `BuyerOnly` buys Portal and Halo, and trying to buy Celeste (listed this same day) fails |
| 2 | Users created on day 1 log in; `Studio01` lists Stardew Valley; games listed on day 1 are bought; a duplicate purchase is rejected |
| 3 | Purchases, an admin refund, the $1000 per-session credit limit, a sell-standard user trying to buy |
| 4 | Admin creates `Temp01` and deletes `Studio01` (Stardew Valley listing removed). The Back End rejects a purchase from `Studio01` made in a later session that same day |
| 5 | `Temp01` (created on day 4) logs in; deleted `Studio01` cannot log in; final purchase and refund |

## How the Front End is tested
The Front End has no separate unit-test suite in this phase; the pytest tests in `backend/tests/`
cover the Python Back End only. The Front End is tested by running the five days of scripted
sessions in `sessions/day1` to `sessions/day5` through the Daily and Weekly scripts. Each session's
transactions go into the merged file, and the resulting master files in `output/day1` to
`output/day5` are checked against the expected account, game and collection changes.
