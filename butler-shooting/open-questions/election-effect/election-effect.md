# Did the Butler shooting change the 2024 election?

*Written October 13, 2026; tightened October 15.*

Data, code and charts are in this folder: `data/`, `figures/`, and the scripts `analyze.py`, `chart.py`, `polls.py` and `states.py`.

## The short answer

The shooting moved gamblers and investors a lot and voters a little. Within five hours, bettors raised Trump's chance of winning by 10 percentage points. On the next trading day, investors bid up his social media company's stock by half. National polls showed no measurable change in support for him. Swing-state polls showed a gain of about one point, too small to separate from polling noise or from the Republican convention that opened two days later. His popularity rose a few points, mostly among Republicans. Within a week, Biden's withdrawal on July 21 had overtaken all of it.

Butler bought Trump about a point for about a week; then the race changed under him. No existing data can show whether the shooting decided the election, though it plausibly made his supporters more eager to vote.

## 1. Betting markets: the clearest evidence

Betting markets react within minutes, so they isolate the shooting from what followed better than polls can. We used the price history of Polymarket's "Presidential Election Winner 2024" market, the largest on the election, with about $3.7 billion wagered. A price of 60 cents on "Trump wins" means bettors gave him about a 60 percent chance.

**That evening.** All day before the shooting, a Trump win sold for 59.5 cents. Crooks fired at 6:11 p.m. Eastern time. For 25 minutes the price barely moved, dipping briefly to 58.5 cents at about 6:25. At 6:36 it began to climb, and by 11 p.m. it reached 69.5 cents. We suspect the delay reflects the news: at first nobody knew whether Trump was alive, and the price rose once it was clear he was only grazed and the photos of his raised fist had spread. The price data cannot confirm why traders acted. The minute-by-minute chart is `figures/polymarket_july13_minute.png`.

**How unusual.** In the two weeks before, the price moved 0.9 points in a typical five-hour stretch. The move after Butler was about 11 times that.

**In votes.** A betting price is a probability, not a vote count, but one can be roughly converted to the other. If bettors saw Trump's final margin as uncertain by about 3.5 points either way, raising his chance from 59.5 to 69.5 percent means expecting him to win by about 1 point more. If they saw the race as more or less certain, the figure ranges from 0.7 to 1.4 points. This is our calculation and rests on that assumption.

**The weeks that followed** (Eastern time):

| Moment | Trump | Biden | Harris |
|---|---|---|---|
| June 27, before the first debate | 59.5% | 33.5% | 1.5% |
| July 12, the day before the shooting | 59.5% | 13.5% | 15.9% |
| July 13, at the first shot (6:11 p.m.) | 59.5% | 19.0% | 11.7% |
| One hour later | 66.5% | 14.0% | 10.0% |
| Five hours later | 69.5% | 15.5% | 7.8% |
| July 16, the convention's second day (the peak) | 71.5% | 16.5% | 5.8% |
| July 18, about 7 p.m., the evening's low, four hours before Trump's acceptance speech | 60.5% | 3.4% | 24.0% |
| July 18, about 11 p.m., during the speech | 62.5% | 4.4% | 22.5% |
| July 21, after Biden withdrew | 63.5% | 0.1% | 28.5% |
| August 1 | 54.5% | 0.1% | 43.4% |
| November 4, the day before the election | 57.0% | 0.1% | 43.0% |

Two things stand out. First, bettors read the shooting as bad news for Kamala Harris: her chance of replacing Biden and winning fell from about 12 percent to about 5. They seem to have expected Democrats to stop pressing Biden to quit, and they were wrong within a week. Second, by the evening of July 18, four hours before Trump's acceptance speech, bettors had begun pricing in Biden's withdrawal, and almost all of Trump's Butler gain was gone. At that low, the price was 60.5 percent, about 1 point above where it stood before the shooting. During the speech it was about 62.5.

**Limits.** In 2024 Polymarket operated offshore and took bets in cryptocurrency. Its traders did not resemble American voters, and later that year a few very large bettors moved its prices. PredictIt and Kalshi, two other betting sites, publish no 2024 price history we could reach.

## 2. Trump Media stock

Investors treat Trump Media & Technology Group, owner of Truth Social, as a bet on Trump's fortunes. Its stock trades on the Nasdaq as DJT. The shooting fell on a Saturday. The stock closed Friday, July 12, at $30.89. It opened Monday, July 15, at $46.20, up 50 percent, and closed at $40.58, up 31 percent, on 81 million shares, about 18 times a normal day's volume. By July 24, three days after Biden withdrew, it had fallen to $30.62, below where it started. Daily prices from Yahoo Finance are in `data/djt_daily.csv`.

## 3. National polls: no measurable change

**Method.** Some polling firms consistently show Trump a point or two stronger than others. To cancel that out, we compared each firm only with itself. For every national Biden-versus-Trump poll taken after the shooting and finished before Biden withdrew, we found the same firm's latest poll since the June 27 debate and measured how Trump's lead changed. Most polls come from Wikipedia's list of 2024 national polls; CBS News/YouGov and The Economist/YouGov, which Wikipedia omits, come from the pollsters' releases.

| Polling firm | Earlier poll | Trump's lead | Poll after the shooting | Trump's lead | Change |
|---|---|---|---|---|---|
| Reuters/Ipsos | July 1–2 | tied | July 15–16 | +2 | +2 |
| Morning Consult | July 5–7 | +2 | July 15 | +1 | −1 |
| Forbes/HarrisX | June 28–30 | +4 | July 13–15 | +2 | −2 |
| SurveyUSA | June 28 | +2 | July 12–15 | +1 | −1 |
| The Economist/YouGov | July 7–9 | +3 | July 13–16 | +2 | −1 |
| CBS News/YouGov (likely voters) | June 28–July 2 | +2 | July 16–18 | +5 | +3 |
| **Average** | | | | | **0.0** |

**Result.** On average, Trump's lead did not change. The firms ranged from 2 points worse for Trump to 3 points better, about what sampling error alone would produce. Six comparisons rule out a large effect, 3 points or more, but not a 1-point bump like the one the betting market implied. The only clear gain, from CBS News, came from interviews taken during the convention, so it mixes the two events. Without CBS, the average is a loss of about half a point.

**The averages at the time.** On July 19, Forbes reported that the RealClearPolitics average had Trump ahead by 3.0 points, up 1.5 since the debate, mostly before Butler, and that FiveThirtyEight's had him ahead by 3.2. A Durham University analysis estimated that Trump's popularity and his lead over Biden each rose 1 to 2 points in the days after the shooting.

**What we could not get.** FiveThirtyEight kept the most complete database of 2024 polls until ABC News shut it down in March 2025. The database survives on the Internet Archive's Wayback Machine, which this project's network blocks, so we used Wikipedia's shorter list. Wikipedia lists few Biden–Trump polls for the week after the shooting, partly because many pollsters waited for the convention or switched to asking about Harris.

## 4. Swing-state polls: perhaps a one-point gain

We ran the same comparison in the seven states that decided the election: Pennsylvania, Michigan, Wisconsin, Arizona, Georgia, Nevada and North Carolina. Two firms, Emerson College and Public Policy Polling, polled the same states before and after the shooting, giving nine comparisons.

| State | Polling firm | Trump's lead before | Trump's lead after | Change |
|---|---|---|---|---|
| Pennsylvania | Public Policy Polling | +3 (July 11–12) | +5 (July 17–18) | +2 |
| Pennsylvania | Emerson College | +5 (June 30–July 2) | +5 (July 15–16) | 0 |
| Michigan | Public Policy Polling | +1 (July 11–12) | +3 (July 17–18) | +2 |
| Michigan | Emerson College | +1 (June 30–July 2) | +3 (July 15–16) | +2 |
| Wisconsin | Emerson College | +3 (June 30–July 2) | +5 (July 15–16) | +2 |
| Arizona | Public Policy Polling | +8 (July 10–11) | +6 (July 17–20) | −2 |
| Arizona | Emerson College | +4 (June 30–July 2) | +7 (July 15–16) | +3 |
| Georgia | Emerson College | +5 (June 30–July 2) | +6 (July 15–16) | +1 |
| Nevada | Emerson College | +6 (June 30–July 2) | +5 (July 15–16) | −1 |
| **Average** | | | | **+1.0** |

Trump's lead grew by 1 point on average, matching the betting market's implied gain. The evidence is weak for three reasons: only two firms are involved; sampling error across nine polls could produce a 1-point gain; and every later poll was taken during the convention, which usually gives the nominee a bounce of its own. Public Policy Polling, which took three of these polls, works mainly for Democratic clients. The full list is in `data/swing_state_polls.csv`.

## 5. Trump's popularity

Polls asking whether people viewed Trump favorably showed a rise:

- **ABC News/Ipsos:** 40 percent viewed him favorably after the shooting and the convention, the highest in four years of their polling.
- **Yahoo News/YouGov:** his favorable rating rose from 39 to 43 percent and his unfavorable rating fell from 56 to 53. Most of the gain came from Republicans, whose favorable view rose from 83 to 88 percent. Yahoo called this a return to his normal level, not a breakthrough.
- **Emerson College:** no change; his favorability held at 46 percent.

The shooting seems to have brought back Republicans who had soured on Trump rather than winning over anyone new.

## 6. Money

The Trump campaign says it and its affiliated committees raised $138.7 million in July 2024, up from just under $112 million in June. The day after the shooting, the campaign was texting donation requests with an image of Trump's raised fist and the words "I will NEVER SURRENDER." But the July total includes the convention, and Harris raised more in her first week than Trump did all month. The Federal Election Commission's public data service refused our requests for day-by-day figures, so those remain to be checked.

## 7. How voters explained their choice

On Election Day, the Associated Press and Fox News surveyed voters for their joint VoteCast poll. According to Wikipedia's summary (we have not seen the original table), 16 percent of voters called the attempts on Trump's life, at Butler and at his Florida golf course in September, the most important factor in their vote, and 81 percent of them chose Trump. Most of these voters were very likely Trump supporters already, so the figure measures how much the attempts motivated his base, not how many voters they converted.

## 8. Other research

- **Partisan attitudes.** A December 2024 study in the Proceedings of the National Academy of Sciences used a daily national survey running 26 days before the shooting and 4 days after, re-interviewing 345 of the same people. Afterward, Republicans grew less supportive of political violence and more attached to their party; Democrats did not change. The study did not ask about votes.
- **Social media.** A 2025 study (arXiv 2501.09950) found that sentiment toward Trump on social media rose significantly after the shooting, by similar amounts in Republican, Democratic and swing states. The authors read this as sympathy, not deeper partisanship.
- **Belief that it was staged.** Two days after the shooting, a Morning Consult poll found that about one American in five thought it plausible the shooting was staged, including a third of Biden supporters. In May 2026, an NPR poll found most Americans unsure whether the attempts on Trump's life were real.

## 9. Why cause and effect can't be separated

Butler fell in the most crowded month of the campaign:

| Date | Event | Likely effect on Trump |
|---|---|---|
| June 27 | Biden's poor debate | Helped Trump; still feeding into polls in early July |
| **July 13** | **The shooting at Butler** | |
| July 15 | A federal judge dismissed Trump's classified-documents case; Trump named J.D. Vance as his running mate; the Republican convention opened | Helped Trump (the usual convention bounce) |
| July 18 | Trump's acceptance speech | Mixed reviews |
| July 21 | Biden withdrew | Reset the race |
| September 15 | A second attempt on Trump's life, at his Florida golf course | Voters and Election Day polls lumped the two together |

The shooting had two clear days before the next major event, and almost no poll fell entirely within them. Only the betting market, moving minute by minute, captures the shooting's effect alone.

## 10. What we could still do

1. Get FiveThirtyEight's full 2024 poll database, which needs network access to the Wayback Machine, and repeat the comparison for every firm, with a statistical model that accounts for each firm's lean and for the post-debate trend.
2. Get the Federal Election Commission's daily donation records for the Trump campaign and its fundraising platform, WinRed, for the 48 hours after the shooting and the week before.
3. Check Pennsylvania's voter registration statistics for a rise in Republican registrations in July 2024.
4. Check Google search trends for "Trump" and "register to vote" around July 13.
5. Find the original AP VoteCast table on the assassination attempts.

## Sources

- **Betting prices:** Polymarket's public price-history service (`clob.polymarket.com/prices-history`), market "Presidential Election Winner 2024."
- **Trump Media stock:** Yahoo Finance daily prices for DJT.
- **National polls:** [Wikipedia, "Nationwide opinion polling for the 2024 United States presidential election"](https://en.wikipedia.org/wiki/Nationwide_opinion_polling_for_the_2024_United_States_presidential_election). The page as it stood on August 4, 2024, lists the same polls.
- **Swing-state polls:** Wikipedia's pages on the 2024 presidential election in each of the seven states.
- [The Economist/YouGov poll, July 13–16, 2024](https://today.yougov.com/politics/articles/50102-trump-lead-biden-age-harris-vance-conventions-july-13-16-2024-economist-yougov-poll)
- [CBS News/YouGov poll, reported by The Hill](https://thehill.com/homenews/campaign/4780683-trump-expands-lead-on-biden-after-shooting-polls/)
- [Reuters/Ipsos poll, July 16, 2024](https://www.ipsos.com/en-us/race-presidency-remains-unchanged-wake-assassination-attempt-trump)
- [ABC News/Ipsos poll on Trump's favorability](https://abc7.com/post/trump-favorability-rises-following-shooting-majority-americans-want/15077754/)
- [Yahoo News/YouGov poll](https://news.yahoo.com/news/new-yahoo-newsyougov-poll-just-28-of-americans-say-assassination-attempt-changed-trump-for-the-better-201011662.html)
- [Forbes, July 19, 2024, on the polling averages](https://www.forbes.com/sites/saradorn/2024/07/19/biden-vs-trump-2024-election-polls-trump-expands-his-lead-as-dems-pressure-biden-to-drop-out/)
- [Durham University analysis](https://www.durham.ac.uk/research/current/thought-leadership/2024/09/trump-survived-another-apparent-assassination-attempt--but-it-wont-have-the-same-positive-effect-on-his-polling/)
- [Newsweek, "Trump's poll numbers have barely budged a month after assassination attempt"](https://www.newsweek.com/donald-trump-presidential-polls-rating-kamala-harris-1938717)
- [WABE/AP on the Trump campaign's July fundraising](https://www.wabe.org/trump-campaign-reports-raising-139-million-in-july-falling-short-of-harris-first-week-total/)
- [Proceedings of the National Academy of Sciences study on partisan attitudes](https://www.pnas.org/doi/10.1073/pnas.2414689121)
- [arXiv study of social media sentiment](https://arxiv.org/pdf/2501.09950)
- [NPR poll, May 2026](https://www.npr.org/2026/05/11/nx-s1-5818557/poll-trump-assassination-attempts-conspiracy-theories)
- [Wikipedia's article on the shooting, for the AP VoteCast figure and the Morning Consult poll](https://en.wikipedia.org/wiki/Attempted_assassination_of_Donald_Trump_in_Pennsylvania)
