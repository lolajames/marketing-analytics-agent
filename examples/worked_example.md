# Worked example

Input: examples/sample_campaigns.csv (5 channels, daily rows).
Command: python scripts/calculate_metrics.py examples/sample_campaigns.csv

## Data check
All required columns found (channel, spend, impressions, clicks, conversions, revenue). No rows skipped. All metrics calculated. Gross margin not provided, so profitability was not assessed.

## Metrics (calculated by the script)
Working for each value (formula, inputs, result) is listed under the table in the real report, for example: Email ROAS = revenue divided by spend, from the script output.
| Channel | ROAS | CTR | Conversion rate | CAC |
|---|---|---|---|---|
| Email | 2.82 | 3.18% | 8.36% | 2.03 |
| Google Ads | 2.66 | 4.20% | 5.03% | 8.28 |
| LinkedIn | 1.34 | 1.13% | 3.22% | 122.22 |
| Meta | 1.32 | 2.59% | 2.06% | 34.91 |
| TikTok | 0.51 | 1.44% | 0.39% | 127.58 |
| Median | 1.34 | 2.59% | 3.22% | 34.91 |

## Interpretation (inference, not a calculated fact)
TikTok has the lowest ROAS (0.51). It returns less revenue than it spends. The script's vs_median field shows TikTok below the median on ROAS, CTR and conversion rate, with CAC above it, which fits pattern one (targeting or creative). Meta is at the median on ROAS and CTR (within the 5 percent band) but below it on conversion rate, which fits pattern two (post-click). No outside benchmark was used; comparisons are against this account's own channel median.

## Missing data example
Running the script on examples/sample_missing_revenue.csv blocks ROAS for Meta (no revenue), leaves its other metrics intact, and lists Meta under channels_excluded_from_ranking. The skill then asks the person to choose: supply the data, run with the metric undefined, or skip the step.

## Tied channels example
When the best and worst ROAS sit close together, the script sets effectively_tied to true in roas_spread (spread under 10 percent of the median ROAS). The skill then names no weak channel, no pattern and no fix. It says the channels perform alike and suggests looking at campaign-level or period-level data. In the sample above the spread is large (about 172 percent), so the diagnosis proceeds.

## Messy data examples
Formatted cells: if a file holds "$233.62", "1,180.40" or "391 clicks", the script lists every such cell under cells_not_readable and blocks the metrics that depend on them. The skill names every cell, asks once whether to read them as plain numbers, then reruns with --clean-numbers and reports each change under cells_cleaned. Nothing is cleaned silently and the original file is never edited.

Channel names: Meta, meta and "Meta " are grouped as one channel by the script, which reports the spellings it grouped. Facebook Ads is a different name, so the skill asks. If the user agrees, it reruns with --merge "Facebook Ads=Meta".

Blank channel cells: rows with no channel are left out only with the user's choice. The skill states how many rows and which row numbers, and says the affected channels now rest on fewer rows.

Empty file: a file with only a header row makes the script stop with an error message. The skill relays it and analyses nothing.

## Benchmark example
python scripts/calculate_metrics.py data.csv --benchmark ctr=2% --benchmark roas=2.0
The script compares each channel with those values in the vs_benchmark field (better, worse or level, with CAC read the right way round). A metric with no benchmark is still compared with the channel median, and the report says so.

## Working lines
Every metric in the script output has a working field, for example: CTR = clicks divided by impressions = 2,526 divided by 60,145 = 4.20%. The skill copies these lines word for word under the results table. It never retypes the numbers, because a retyped input can be wrong even when the result is right.

## Researched benchmarks, extra rules
Two yardsticks: when the channel median and a researched benchmark point to different patterns for one channel, the report shows both readings and says the conclusion depends on which yardstick the user trusts.
Cost figures: a cost per acquisition or cost per lead is not CAC. It is compared only when the currency matches or the user confirms it, and the report says the two are treated as the same measure. Otherwise CAC is left out of every benchmark verdict.
Undated sources: a page with no publication year is listed as undated and not used for a verdict.
Tied channels: a benchmark gap may be reported as a fact with its source, but it is never called a weak channel, a soft spot or a pattern.
