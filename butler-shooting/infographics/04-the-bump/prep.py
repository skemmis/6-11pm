"""Data for piece four, "The Bump": how Butler moved the betting odds, compared with other events.

Reads (read-only):
- open-questions/election-effect/data/polymarket_trump_10min.csv: the gaps thread's 10-minute series of
  the price of "Trump wins" in Polymarket's "Presidential Election Winner 2024" market, June 20 to Aug 15, 2024.
- raw/t_{debate,butler,exit}.json in this folder: one-minute prices for the same token around three events,
  fetched on 2026-10-13 from clob.polymarket.com/prices-history (fidelity=1), 12 hours before to 36 hours after.

Writes data.json. Prices are in points (cents on the dollar, so 59.5 means bettors gave Trump a 59.5% chance).
Times are seconds; event-aligned series are hours from the event.
"""

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
EE = Path("/mnt/project-files/butler-shooting/open-questions/election-effect/data")
ET = pd.Timedelta(hours=4)  # Eastern daylight time

# Event moments in UTC. Debate start, first shot and Biden's post are exact; the speech and the Walz pick are
# the hour the news broke, rounded, and the page says so.
EVENTS = [
    {"key": "debate", "label": "Debate", "long": "The first debate begins", "utc": "2024-06-28 01:00", "et": "June 27, 9 p.m."},
    {"key": "butler", "label": "Butler", "long": "The shooter fires at Trump", "utc": "2024-07-13 22:11:33", "et": "July 13, 6:11 p.m."},
    {"key": "speech", "label": "Convention speech", "long": "Trump accepts the nomination", "utc": "2024-07-19 03:00", "et": "July 18, about 11 p.m."},
    {"key": "exit", "label": "Biden exits", "long": "Biden quits the race", "utc": "2024-07-21 17:46", "et": "July 21, 1:46 p.m."},
    {"key": "walz", "label": "Walz pick", "long": "Harris picks Gov. Tim Walz of Minnesota as her running mate", "utc": "2024-08-06 13:15", "et": "Aug. 6, about 9 a.m."},
]


def at(s, t):
    return float(s[:t].iloc[-1])


SMOOTH_MIN = 15  # Sam (20:38) found the minute lines jumpy because trades bounce between half-cent ticks


def smooth(s, event):
    """Median of trades in a centred 15-minute window, then a centred 15-minute mean, on a one-minute grid.
    The two sides of the event are smoothed separately, so the line neither starts rising before the event
    nor lags behind it."""
    g = s.resample("1min").last().ffill()
    def side(x):
        x = x.rolling(SMOOTH_MIN, center=True, min_periods=1).median()
        return x.rolling(SMOOTH_MIN, center=True, min_periods=1).mean()
    return pd.concat([side(g[g.index < event]), side(g[g.index >= event])])


def load_min(n):
    h = json.loads((HERE / f"raw/t_{n}.json").read_text())["history"]
    return pd.Series([x["p"] for x in h], index=pd.to_datetime([x["t"] for x in h], unit="s", utc=True))


def main():
    T = pd.read_csv(EE / "polymarket_trump_10min.csv", parse_dates=["utc"]).set_index("utc").price
    T10 = T.resample("10min").last().ffill()

    # 1. The evening of July 13, minute by minute, noon to noon Eastern.
    shot = pd.Timestamp("2024-07-13 22:11:33", tz="UTC")
    b = load_min("butler")
    day = b[shot - pd.Timedelta(hours=6, minutes=11, seconds=33):shot + pd.Timedelta(hours=17, minutes=48)]
    sday = smooth(b, shot)[day.index[0]:day.index[-1]]
    day_pts = [[round((t - shot).total_seconds() / 60, 1), round(100 * p, 2)] for t, p in sday.items()]
    print("smoothed at +5h", round(100 * at(sday, shot + pd.Timedelta(hours=5)), 2))
    lo = day[shot:shot + pd.Timedelta(minutes=30)]
    print("after shot, 30-min low", lo.min() * 100, "at", (lo.idxmin() - ET))
    climb = day[shot:][day[shot:] > at(day, shot) + 0.004].index[0]
    print("first price above shot level", climb - ET)

    # 2. Event-aligned minute series, change in points from the event moment.
    aligned = {}
    for key, n in [("debate", "debate"), ("butler", "butler"), ("exit", "exit")]:
        ev = pd.Timestamp(next(e for e in EVENTS if e["key"] == key)["utc"], tz="UTC")
        s = load_min(n)
        p0 = at(s, ev)
        w = s[ev - pd.Timedelta(hours=3):ev + pd.Timedelta(hours=30)]
        w = smooth(s, ev)[ev - pd.Timedelta(hours=3):ev + pd.Timedelta(hours=30)].resample("2min").last()
        aligned[key] = {"p0": round(100 * p0, 2),
                        "pts": [[round((t - ev).total_seconds() / 3600, 3), round(100 * (p - p0), 2)] for t, p in w.items()]}
        peak = w[ev:ev + pd.Timedelta(hours=6)]
        print(key, "p0", 100 * p0, "peak within 6h", round(100 * (peak.max() - p0), 1), "at", round((peak.idxmax() - ev).total_seconds() / 3600, 2), "h",
              "low", round(100 * (peak.min() - p0), 1))

    # 3. Change N hours after each event, from the 10-minute series, N = 0..48.
    events = []
    for e in EVENTS:
        ev = pd.Timestamp(e["utc"], tz="UTC")
        p0 = at(T10, ev)
        ch = [round(100 * (at(T10, ev + pd.Timedelta(hours=h)) - p0), 1) for h in range(0, 49)]
        events.append({**e, "p0": round(100 * p0, 1), "change_by_hour": ch, "t": int(ev.timestamp())})
        print(e["key"], "p0", round(100 * p0, 1), "1h", ch[1], "5h", ch[5], "24h", ch[24], "48h", ch[48])

    # Baseline: standard deviation of 5-hour moves in the two weeks before the shooting (election-effect.md: 0.9).
    base = T["2024-06-29":"2024-07-12 23:59"].resample("1h").last().ffill()
    typ5 = round(float(((base.shift(-5) - base).dropna() * 100).std()), 1)  # the write-up calls this standard deviation the average move
    print("typical 5h move", typ5)

    # Largest 5-hour rise of the whole series.
    d5 = (T10.shift(-30) - T10) * 100
    print("largest 5h rise", round(d5.max(), 1), "starting", d5.idxmax() - ET)
    others = d5[(d5.index < shot - pd.Timedelta(hours=6)) | (d5.index > shot + pd.Timedelta(hours=1))]
    print("largest 5h rise not starting near Butler", round(others.max(), 1), "starting", others.idxmax() - ET)

    data = {"shot_utc": int(shot.timestamp()), "day": day_pts, "aligned": aligned, "events": events,
            "typical_5h_move": typ5, "smooth_minutes": SMOOTH_MIN,
            "marks": {"jun27_before_debate": 59.5, "jul12": 59.5, "shot": 59.5, "plus1h": 66.5, "plus5h": 69.5,
                      "jul16_peak": 71.5, "jul18_speech": 60.5, "jul21_after_exit": 63.5, "aug1": 54.5}}
    (HERE / "data.json").write_text(json.dumps(data))
    print("wrote data.json", len(json.dumps(data)) // 1024, "KB")


if __name__ == "__main__":
    main()
