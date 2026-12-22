"""Pull FanDuel NHL shots-on-goal props from The Odds API and compare them to the model.

Setup:  export ODDS_API_KEY=your_key      (free key: https://the-odds-api.com)
Usage:  python src/odds.py [YYYY-MM-DD]            opening pull: price all props, log them (run predict.py first)
        python src/odds.py [YYYY-MM-DD] --close    closing pull: only games starting in the next 45 min

Every run saves a timestamped snapshot of the lines to data/odds_snapshots/. Run it again just before
puck drop; the last snapshot before each game starts is used as the closing line for CLV in clv.py.
Writes results/edges_<date>.csv: model probability vs FanDuel's no-vig probability, edge and EV per side.

Cost: 1 credit per game per run (one market, one bookmaker). A 7-game night is 7 credits; the free plan
has 500 per month.
"""
import os, re, sys, unicodedata
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import requests
import joblib
from train import p_over

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.the-odds-api.com/v4/sports/icehockey_nhl"
BOOK = os.environ.get("ODDS_BOOK", "fanduel")
MARKETS = "player_shots_on_goal"
TZ = ZoneInfo("America/Toronto")
ALIASES = {}  # book name -> model name, for any player whose names don't match after normalizing


def norm(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii)\b", "", s)
    return re.sub(r"[^a-z]", "", s)


def implied(american):
    a = np.asarray(american, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(a < 0, -a / (-a + 100), 100 / (a + 100))
    return np.where(a < 0, -a / (-a + 100), 100 / (a + 100))


def payout(american):
    a = np.asarray(american, dtype=float)
    return np.where(a < 0, 100 / -a, a / 100)  # profit per $1 staked


def fetch(date, key, window_min=None, skip=()):
    """Pull FanDuel SOG props for unstarted games on `date`. With window_min, only games starting within
    that many minutes (closing-line mode). The events list is free; each game's odds cost 1 credit."""
    events = requests.get(f"{API}/events", params={"apiKey": key}, timeout=30)
    events.raise_for_status()
    rows, now = [], datetime.now(timezone.utc)
    for ev in events.json():
        start = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if start.astimezone(TZ).strftime("%Y-%m-%d") != date or start < now or ev["id"] in skip:
            continue
        if window_min is not None and (start - now).total_seconds() > window_min * 60:
            continue
        try:
            r = requests.get(f"{API}/events/{ev['id']}/odds", timeout=30, params={
                "apiKey": key, "bookmakers": BOOK, "markets": MARKETS, "oddsFormat": "american"})
            r.raise_for_status()
        except requests.RequestException as ex:  # keep the games already paid for; the next run retries this one
            print(f"odds: {ev['away_team']} @ {ev['home_team']} failed ({type(ex).__name__})"); continue
        print(f"{ev['away_team']} @ {ev['home_team']}  (credits left: {r.headers.get('x-requests-remaining')})")
        rows += parse_event(r.json())
    return pd.DataFrame(rows)


def parse_event(ev):
    rows = []
    for b in ev.get("bookmakers", []):
        for m in b["markets"]:
            for o in m["outcomes"]:
                rows.append({"event_id": ev["id"], "commence_time": ev["commence_time"],
                             "game": f"{ev['away_team']} @ {ev['home_team']}", "book": b["key"],
                             "market": m["key"], "player": o["description"], "side": o["name"].lower(),
                             "line": float(o["point"]), "price": int(o["price"]), "book_update": m["last_update"]})
    return rows


def edges(lines, proj, alpha):
    w = lines.pivot_table(index=["game", "commence_time", "player", "line"], columns="side",
                          values="price", aggfunc="first").reset_index()
    for side in ("over", "under"):
        if side not in w:
            w[side] = np.nan
    w["key"] = w.player.map(lambda n: norm(ALIASES.get(n, n)))
    proj = proj.assign(key=proj.name.map(norm))
    m = w.merge(proj[["key"] + (["playerId"] if "playerId" in proj else []) + ["name", "team", "opp", "proj_toi", "proj_sog"]], on="key", how="left")
    unmatched = sorted(m[m.proj_sog.isna()].player.unique())
    if unmatched:
        print("No projection for (check lineup/name, add to ALIASES):", ", ".join(unmatched))
    m = m.dropna(subset=["proj_sog"]).copy()

    m["model_over"] = p_over(m.line.values, m.proj_sog.values, alpha)
    both = m.over.notna() & m.under.notna()
    io, iu = implied(m.over.fillna(100)), implied(m.under.fillna(100))
    m["book_hold"] = np.where(both, io + iu - 1, np.nan)
    m["novig_over"] = np.where(both, io / (io + iu), np.nan)  # one-sided lines: no fair line to compare
    m["edge_over"] = m.model_over - m.novig_over
    m["ev_over"] = np.where(m.over.notna(), m.model_over * payout(m.over.fillna(100)) - (1 - m.model_over), np.nan)
    m["ev_under"] = np.where(m.under.notna(), (1 - m.model_over) * payout(m.under.fillna(100)) - m.model_over, np.nan)
    m["best_side"] = np.where(m.ev_over.fillna(-9) >= m.ev_under.fillna(-9), "over", "under")
    m["best_ev"] = m[["ev_over", "ev_under"]].max(axis=1)
    # Blend: the 50/50 mix of model and FanDuel's no-vig line has the best log loss of the three, so picks use it.
    # Raw model EV is kept for comparison. One-sided lines have no fair line, so the blend falls back to the model.
    m["blend_over"] = np.where(both, BLEND_W * m.model_over + (1 - BLEND_W) * m.novig_over, m.model_over)
    bo = m.blend_over
    m["blend_ev_over"] = np.where(m.over.notna(), bo * payout(m.over.fillna(100)) - (1 - bo), np.nan)
    m["blend_ev_under"] = np.where(m.under.notna(), (1 - bo) * payout(m.under.fillna(100)) - bo, np.nan)
    m["blend_side"] = np.where(m.blend_ev_over.fillna(-9) >= m.blend_ev_under.fillna(-9), "over", "under")
    m["blend_ev"] = m[["blend_ev_over", "blend_ev_under"]].max(axis=1)
    m["blend_pick"] = m.blend_ev >= BLEND_EV
    m["check_news"] = m.best_ev > STALE_EV   # raw edge this big is usually a lineup change or a stale line
    cols = ["game"] + (["playerId"] if "playerId" in m else []) + ["name", "team", "line", "over", "under", "proj_toi", "proj_sog", "model_over", "novig_over",
            "edge_over", "book_hold", "ev_over", "ev_under", "best_side", "best_ev", "blend_over", "blend_side", "blend_ev",
            "blend_pick", "check_news", "commence_time"]
    return m[cols].sort_values("blend_ev", ascending=False).round(3)


SNAP = ROOT / "data/odds_snapshots"
PROPS_LOG = ROOT / "results/props_log.csv"
PAPER_EV = 0.05  # old rule: every prop at or above this raw-model EV is tracked as a paper pick
BLEND_W = 0.5    # model weight in the blend with FanDuel's no-vig line
BLEND_EV = 0.02  # new rule: props at or above this blend EV are picks (blending halves the edge, so the bar is lower)
STALE_EV = 0.15  # raw EV above this gets a "check news" flag
PREGAME_LOG = ROOT / "results/pregame_log.csv"


def save_snapshot(lines, date):
    stamp = datetime.now(TZ).strftime("%Y-%m-%dT%H%M")
    SNAP.mkdir(parents=True, exist_ok=True)
    lines.assign(pulled_at=stamp).to_csv(SNAP / f"{date}_{stamp}.csv", index=False)
    return stamp


def game_lines(date, key):
    """Moneyline + total for every game on `date` (one call for the whole slate: 2 credits). Saved for future
    training: game pace isn't in the model yet, and historical totals can't be pulled later on the free plan."""
    r = requests.get(f"{API}/odds", timeout=30, params={"apiKey": key, "bookmakers": BOOK,
                     "markets": "h2h,totals", "oddsFormat": "american"})
    r.raise_for_status()
    rows = []
    for ev in r.json():
        start = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if start.astimezone(TZ).strftime("%Y-%m-%d") != date:
            continue
        for b in ev.get("bookmakers", []):
            for m in b["markets"]:
                for o in m["outcomes"]:
                    rows.append({"event_id": ev["id"], "commence_time": ev["commence_time"], "home": ev["home_team"],
                                 "away": ev["away_team"], "book": b["key"], "market": m["key"], "name": o["name"],
                                 "point": o.get("point"), "price": o["price"], "book_update": m["last_update"]})
    if rows:
        out = ROOT / "data/game_lines"; out.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(TZ).strftime("%Y-%m-%dT%H%M")
        pd.DataFrame(rows).assign(pulled_at=stamp).to_csv(out / f"{date}_{stamp}.csv", index=False)
    print(f"odds: saved moneyline/total for {len({x['event_id'] for x in rows})} games "
          f"(credits left: {r.headers.get('x-requests-remaining')})")


def entry(date, key):
    """Opening pull: price every prop vs the model and log them all (paper picks flagged).
    Each game is pulled once a day, so repeat runs only pick up games whose props weren't posted before."""
    proj_path = ROOT / f"results/projections_{date}.csv"
    if not proj_path.exists():
        print(f"odds: no projections for {date} (no games?)"); return None
    SNAP.mkdir(parents=True, exist_ok=True)
    lines_done = SNAP / f"game_lines_{date}.txt"
    if not lines_done.exists():  # 2 credits, once a day
        try:
            game_lines(date, key)
            lines_done.write_text("done")
        except requests.RequestException as ex:  # not charged: the next run retries. Never blocks the props pull
            print("odds: game lines failed:", type(ex).__name__)
        except Exception as ex:  # already charged: don't pay for the same bad response again
            lines_done.write_text("failed")
            print("odds: game lines failed:", ex)
    done_path = SNAP / f"opened_{date}.txt"
    done = set(done_path.read_text().split()) if done_path.exists() else set()
    lines = fetch(date, key, skip=done)
    if lines.empty:
        print("odds: no new SOG props posted"); return None
    stamp = save_snapshot(lines, date)
    done_path.write_text("\n".join(sorted(done | set(lines.event_id))))
    alpha = joblib.load(ROOT / "models/sog_gbm.joblib")["alpha"]
    e = edges(lines, pd.read_csv(proj_path), alpha)
    edges_path = ROOT / f"results/edges_{date}.csv"
    if done and edges_path.exists():  # later pull: add the new games to today's file
        pd.concat([pd.read_csv(edges_path), e], ignore_index=True).drop_duplicates(["name", "line"], keep="first") \
            .sort_values("blend_ev", ascending=False).to_csv(edges_path, index=False)
    else:
        e.to_csv(edges_path, index=False)
    log = e.assign(date=date, pulled_at=stamp, paper_pick=e.best_ev >= PAPER_EV)
    if PROPS_LOG.exists():  # keep the FIRST price seen for each prop: that is the price a paper bet would get
        old = pd.read_csv(PROPS_LOG)
        log = pd.concat([old, log], ignore_index=True).drop_duplicates(["date", "name", "line"], keep="first")
    log.to_csv(PROPS_LOG, index=False)
    print(f"odds: {len(e)} props priced, {int(e.blend_pick.sum())} blend picks at {BLEND_EV:.0%}+ EV "
          f"({int((e.best_ev >= PAPER_EV).sum())} under the old {PAPER_EV:.0%} raw-model rule)")
    return e


def close(date, key, window_min=45):
    """Closing pull: snapshot only games about to start, once each. Also prices those props against the model
    (pregame picks): by 45 min before puck drop lineups and starting goalies are usually known, so these are the
    picks you could actually bet after checking news. Costs no extra credits: it reuses the closing pull."""
    done_path = SNAP / f"closed_{date}.txt"
    done = set(done_path.read_text().split()) if done_path.exists() else set()
    lines = fetch(date, key, window_min=window_min, skip=done)
    if lines.empty:
        print("odds close: no games starting soon"); return
    save_snapshot(lines, date)
    SNAP.mkdir(parents=True, exist_ok=True)
    done_path.write_text("\n".join(sorted(done | set(lines.event_id))))
    print(f"odds close: saved closing lines for {lines.game.nunique()} game(s)")
    try:
        pregame(lines, date)
    except Exception as ex:  # never lose the closing snapshot over this
        print("odds close: pregame pricing failed:", ex)


def pregame(lines, date):
    proj_path = ROOT / f"results/projections_{date}.csv"
    if not proj_path.exists():
        return
    alpha = joblib.load(ROOT / "models/sog_gbm.joblib")["alpha"]
    stamp = datetime.now(TZ).strftime("%Y-%m-%dT%H%M")
    e = edges(lines, pd.read_csv(proj_path), alpha).assign(date=date, pulled_at=stamp)
    out = ROOT / f"results/pregame_{date}.csv"
    if out.exists():
        e = pd.concat([pd.read_csv(out), e], ignore_index=True)
    e = e.drop_duplicates(["name", "line"], keep="first").sort_values("blend_ev", ascending=False)
    e.to_csv(out, index=False)
    log = e
    if PREGAME_LOG.exists():
        log = pd.concat([pd.read_csv(PREGAME_LOG), e], ignore_index=True)
    log.drop_duplicates(["date", "name", "line"], keep="first").to_csv(PREGAME_LOG, index=False)
    print(f"odds close: {int(e.blend_pick.sum())} pregame blend picks so far today")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    date = args[0] if args else datetime.now(TZ).strftime("%Y-%m-%d")
    key = os.environ.get("ODDS_API_KEY") or sys.exit("Set ODDS_API_KEY first (free key at the-odds-api.com)")
    if "--close" in sys.argv:
        close(date, key)
    else:
        e = entry(date, key)
        if e is not None:
            print(e[e.best_ev > 0.03][["game", "name", "line", "over", "under", "proj_sog", "model_over",
                                        "novig_over", "best_side", "best_ev"]].head(30).to_string(index=False))
