"""Nightly automation entry point (run by GitHub Actions, or by hand).

  python src/daily.py auto      what the schedule runs: the morning job if it hasn't finished today, opening odds
                                for games not pulled yet, then the closing pull. Safe to run any number of times
  python src/daily.py morning   add last night's games, grade bets + all props, retrain on Mondays,
                                project today's games, opening odds pull (logs every prop + paper picks)
  python src/daily.py close     closing-line pull for games starting in the next 45 minutes

Each step is independent: one failing (e.g. no props posted yet) doesn't stop the rest.
"""
import json, os, subprocess, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import joblib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
TZ = ZoneInfo("America/Toronto")
STATE = ROOT / "data/run_state"   # one small file per day, committed, so later runs know what is already done
MORNING_HOUR = 8                  # before this (ET), last night's games may not be final
MAX_TRIES = 6                     # morning attempts per day in auto mode, an hour apart (no-game days use these up)


def run(*args):
    print(f"\n=== {' '.join(args)}", flush=True)
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode != 0:
        print(f"!!! step failed (exit {r.returncode}): {' '.join(args)}", flush=True)
    return r.returncode == 0


def needs_retrain():
    path = ROOT / "models/sog_gbm.joblib"
    if not path.exists() or datetime.now(TZ).weekday() == 0:  # every Monday
        return True
    b = joblib.load(path)
    through = b.get("trained_through")
    return through is None or (datetime.now(TZ).date() - datetime.fromisoformat(through).date()).days > 8


def morning():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    state = load_state(today)
    state["tries"] = state.get("tries", 0) + 1
    state["last_try"] = datetime.now(TZ).isoformat()
    ok = run(str(SRC / "update_data.py"))
    if ok and not state.get("retrained") and needs_retrain():
        state["retrained"] = run("-c", "import sys; sys.path.insert(0, 'src'); from train import retrain; retrain(backtest=True)")
    if (ROOT / "results/bets.csv").exists():
        run(str(SRC / "clv.py"))
    run(str(SRC / "grade_props.py"))
    predicted = run(str(SRC / "predict.py"), today)
    state["done"] = bool(ok and predicted and projections(today).exists())
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"{today}.json").write_text(json.dumps(state))
    if predicted:
        opening(today)


def load_state(today):
    path = STATE / f"{today}.json"
    return json.loads(path.read_text()) if path.exists() else {}


def projections(today):
    return ROOT / f"results/projections_{today}.csv"


def opening(today):
    if os.environ.get("ODDS_API_KEY") and projections(today).exists():
        run(str(SRC / "odds.py"), today)   # skips games already pulled today


def auto():
    now = datetime.now(TZ)
    today = now.strftime("%Y-%m-%d")
    state = load_state(today)
    if now.hour >= MORNING_HOUR:
        waited = "last_try" not in state or (now - datetime.fromisoformat(state["last_try"])).total_seconds() >= 3000
        if not state.get("done") and state.get("tries", 0) < MAX_TRIES and waited:
            morning()
        else:
            opening(today)
    close()


def close():
    if os.environ.get("ODDS_API_KEY"):
        run(str(SRC / "odds.py"), datetime.now(TZ).strftime("%Y-%m-%d"), "--close")


if __name__ == "__main__":
    {"auto": auto, "morning": morning, "close": close}[sys.argv[1] if len(sys.argv) > 1 else "auto"]()
