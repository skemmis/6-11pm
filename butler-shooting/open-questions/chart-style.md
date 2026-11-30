# How to make charts for this project

*Written October 13, 2026, after Sam called the election-effect charts the clearest he had seen from Claude; tightened October 15. Every figure for the Butler project follows this recipe. The examples are `election-effect/figures/election_effect_overview.png` and `election-effect/figures/polymarket_july13_minute.png`, drawn by `election-effect/chart.py`.*

## 1. Load the data-visualization guide first

Load Claude's built-in `dataviz` skill (with the Skill tool) before writing chart code. It sets a fixed order: choose the chart's form, assign colors by their job, validate the colors with a script, apply the mark and label rules, then render and inspect. Most of these charts' clarity comes from following that order instead of starting with colors and styling.

## 2. Decide what the chart has to show before drawing it

Write in one sentence what the reader should take away. For the overview chart: "Betting markets jumped after Butler; the polls barely moved." That sentence is the title. A title states the finding; "Polymarket prices, June–August 2024" tells the reader nothing.

Never put two measures on different scales, such as a percentage chance and a polling margin, on one chart with two vertical axes. Stack two panels sharing one horizontal axis. In the overview, the betting market is the taller top panel and the polls the shorter bottom one, in a 3-to-2 height ratio.

## 3. Label things where they are, not in a box

- **Lines:** write each series' name at the right end of its line ("Trump", "Biden", "Harris"), and drop the legend box.
- **Events:** mark each with a thin dashed vertical line through every panel, named once above the top panel. Keep names short ("Debate", "Shooting", "RNC", "Biden exits"). If two would overlap, set one left of its line and one right, or shorten one.
- **The key number:** one callout in words at the point that matters most, with a thin gray connector ("+10 pts in 5 hours (59.5% → 69.5%)"). One or two callouts per chart; never a number on every point.
- **Points:** when a legend is needed, for example to tell dots before the shooting from dots after, keep it small, borderless and gray, and say in words what each mark means.
- **Sources:** one line of small gray text at the bottom.

## 4. Colors

Colors come from the guide's reference palette:

| Use | Color |
|---|---|
| Trump, Republicans, or the main series | red `#e34948` |
| Biden or Democrats | blue `#2a78d6` |
| Harris, or a third series | green `#1baf7a` |
| Main text | near-black `#0b0b0b` |
| Axis labels, tick labels, event labels, sources | gray `#52514e` |
| Gridlines and axis lines | pale gray `#e4e3df` |
| Background | off-white `#fcfcfb` |

Before using a set of series colors, run the guide's checker, which tests whether colorblind readers can tell them apart:

```
node <dataviz skill folder>/scripts/validate_palette.js "#e34948,#2a78d6,#1baf7a" --mode light --pairs all
```

Our first set, with purple for Harris, failed: purple and blue look alike to people with the commonest colorblindness. Green fixed it. Green is faint on the background, so green lines must carry a text label.

Use at most three colors per chart, and the same color for the same thing everywhere: Trump is always red.

## 5. Settings (matplotlib)

`chart.py` uses these settings:

```python
plt.rcParams.update({
    'font.size': 10,
    'axes.edgecolor': '#e4e3df', 'axes.labelcolor': '#52514e',
    'xtick.color': '#52514e', 'ytick.color': '#52514e',
    'figure.facecolor': '#fcfcfb', 'axes.facecolor': '#fcfcfb',
    'axes.spines.top': False, 'axes.spines.right': False,
})
```

- **Lines** are 2 points wide. **Dots** are 36–48 square points, ringed 1.5 points in the background color so overlapping dots stay distinct. Faded dots (alpha 0.45) mark lesser points, such as polls before the event.
- **Gridlines** are horizontal, pale gray, 0.6 points. The zero line is darker gray, 0.8 points.
- **Event lines** are gray, 0.8 points, dashed `(0, (3, 3))`, behind the data.
- **The title** is 12–13 point near-black, left-aligned, padded clear of the event labels.
- **Dates** read plainly ("Jul 15", "6:00 pm"), never ISO. Times are Eastern, as in the news coverage.
- **Size:** about 10 by 7 inches for two panels, 9 by 4 for one wide panel, saved at 170 dpi with `bbox_inches='tight'`.

## 6. Look at the result before you deliver it

The color checker misses layout problems. Open the rendered image (the Read tool shows images) and look for overlapping labels, text off the edge, a misplaced annotation, or a legend over data. Our first renders overlapped "Shooting" and "RNC opens," and the labels on the minute-by-minute chart; a second pass fixed both. Expect at least one fix.

## 7. Write the text around the chart the same way

Captions and explanations follow the project's writing standard: concise, full sentences that say who did what, with each term explained on first use.
