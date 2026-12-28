---
name: marketing-channel-diagnosis
description: Diagnoses why a marketing channel is underperforming from campaign data. Use when a user provides ad or campaign metrics such as spend, revenue, impressions, clicks, and conversions per channel and asks which channels are weak, why, or what to fix. Calculates ROAS, CTR, conversion rate, and CAC, then identifies whether the cause is targeting, post-click experience, or cost efficiency.
---

# Marketing Channel Diagnosis

Requires Python 3 to run the calculation script.

## Rules

- Never calculate metrics yourself. Always run the calculate_metrics script on the data and use its output.
- Show your working. For every figure in the results table, give the formula, the input values, and the result, in a list under the table, not inside the table cells. The script gives each one ready written in its working field. Copy that line word for word. Never retype the numbers or write the working yourself. Show the working for every channel in the table, even when the user asks about one channel, and never point to an earlier report instead.
- If a column needed for a metric is missing, name the exact column and ask the user to choose. Option one, provide the column. Option two, supply an assumed value, which you must label as a user-provided assumption in all output. Option three, skip every metric that depends on that column. Do not skip, substitute zero, or guess on your own. Until the user decides, mark each affected metric as "blocked, awaiting user decision" and do not diagnose any channel using those metrics. Whenever the user chooses to skip, list every skipped metric with the label "SKIPPED by user choice, missing column: (column name)". Place the skipped list before any diagnosis.
- Use only the data provided, plus values the user supplies and benchmarks you research and label. Never estimate or invent values.
- Never say what a result would have been under another choice, for example without a merge, with a different margin or with a channel left out, unless you ran the script that way and read it from the output. Run it, or leave the statement out.
- Never describe a figure as usual, typical, normal, high or low compared with the world outside the file unless it comes from a labelled benchmark with a source. If a figure looks implausible, say it looks unusual and offer two options. Option one, the user confirms the data is real. Option two, you search online for current benchmarks for the user's niche and platform, following the research rules in the Diagnosis section. Search only if the user chooses it.
- Keep fact and interpretation apart. Report the numbers first. Then give your diagnosis under a separate heading called Interpretation, and say it is an inference from the data.
- If the data is too thin to support a conclusion, say so plainly instead of guessing.
- Never edit, clean or rename the user's data by hand. Use the script options in step five, and let the script report every change it made.
- Do not guess why the data looks the way it does, for example that zeros are a tracking gap or that real differences are hidden at a finer level. Report what the file shows. You may say the file cannot explain it, and suggest the user check how the figure is recorded at the source.

## How to run the analysis

Step one, find the data. Ask the user for the campaign data file if it was not provided. It must be a CSV with one row per channel per period.

Step two, match the columns. The data needs a channel column plus some of spend, impressions, clicks, conversions, and revenue. Match columns by meaning, since names vary (for example, cost means spend). State the mapping you used. If a match is unclear, ask the user instead of assuming.

Step three, check which metrics are possible. Each metric needs specific columns:
- ROAS needs spend and revenue
- CTR needs impressions and clicks
- Conversion rate needs clicks and conversions
- CAC needs spend and conversions

If a needed column is missing, follow the missing column rule above before going further. Metrics that do not depend on the missing column can still run.

Step four, ask before running. Stop and ask the user these two questions in one message, and wait for the answers before running the script. Use tappable choice questions whenever the tool is available, one for the margin and one for the benchmark, and plain text only if it is not. The user may not be a marketer, so write every question in plain words, explain each abbreviation in a short phrase, and give every option a one-line description. Mark one option in each question as recommended, as set out below. The app adds a Something else row under every tappable question, so do not list it as an option yourself. Instead end each question by saying the user can choose Something else to type their own answer, for example a margin figure or a mix of targets.

Question one, gross margin. Explain it as the share of each sale left after product costs, for example 40 percent means the business keeps 40 out of every 100 it sells. Options:
- "I'll give my margin", recommended if the user knows it. It lets the report show which channels lose money after ad costs. The user types the figure with Something else, or you ask once for it.
- "Run without it". The report will say profitability was not assessed.

Question two, what the channels are judged against. Options:
- "Compare channels with each other". No outside numbers are needed. Each channel is compared with the middle value of all the channels. Recommended when the file has three or more channels.
- "Research typical figures online". You search the web for typical results in the user's industry on their ad platform, and ask for both. The figures are rough references only. Recommended when the file has only one or two channels, because there is little to compare with.
- "Use my own targets". The user gives the numbers they want to reach. Recommended when the user has already said they have targets. If the user picks it, ask once, in plain words, for the values, with this example: ROAS 2.0, meaning 2 in sales for every 1 spent, and CTR 2%, meaning 2 in every 100 people who see an ad click it. Conversion rate and CAC (cost per customer) can be added too. Ask once because values typed next to a tapped option may be lost. If the user typed targets anywhere in their answers, including Something else, use them and do not ask again.
Any metric the user leaves out is compared with the channel median, and you say so.

Do not run the script until the user has answered, even if the user says to just run it. Say in one line that the two questions decide what the report can claim, and ask them. If the user leaves the margin unanswered after being asked, run without it and say profitability was not assessed. If the benchmark question is unanswered, compare channels with each other using the median, and list that under Assumptions you made, with an offer to rerun against the user's own targets. If the user already answered a question in their request, do not ask it again.

Step five, run the calculate_metrics.py script in the scripts folder of this skill, passing the path to the CSV file. Options, each one added only when it applies:
- --margin 0.4 when the user gave a gross margin, as a decimal or a percent, for example 40%.
- --map spend=cost for each column whose name differs from channel, spend, impressions, clicks, conversions and revenue. Confirm the mapping with the user before running.
- --benchmark ctr=2% or --benchmark roas=2.0 for each benchmark the user gave you or you researched. It accepts roas, ctr, conversion_rate and cac. Write rates with a percent sign. The script then compares every channel with the benchmark in the vs_benchmark field, with the verdict better, worse or level, and CAC read the right way round. Never feed a benchmark in as an extra row of data.
- --merge "Facebook Ads=Meta" when the user agreed that two channel names are the same channel.
- --clean-numbers only after the user approved reading formatted cells as plain numbers, see below.
Use only the script output for numbers, including the medians and the best and worst channel. Do not recalculate, round, or adjust them.

Read these fields of the output before reporting anything:
- error. If present, the script stopped. Tell the user the message in plain words and do not analyse anything. This is what happens with an empty file.
- skipped_no_channel. If rows have no channel name, state how many and which row numbers, say you cannot tell which channel they belong to, and ask the user whether to leave them out or tell you the channel. Leaving them out is allowed only with the user's choice. State that the channels rest on fewer rows.
- channel_name_variants_merged. The script treats spelling differences in case and spacing as one channel, for example Meta, meta and "Meta ". State which spellings it grouped.
- rows_per_channel. If two channel names could be the same channel but differ in more than case and spacing, for example Meta and Facebook Ads, do not assume. Ask the user, and if they agree rerun with --merge.
- cells_not_readable. The script lists every cell it cannot read as a number, with row, column and value, and marks the ones that --clean-numbers could read. Check this list in full before you ask the user anything, so you ask once and miss none. In that question, list every blocked metric for each channel exactly as the script's channels field reports it. A spend cell blocks ROAS and CAC, a revenue cell blocks ROAS, a clicks cell blocks CTR and conversion rate, an impressions cell blocks CTR, and a conversions cell blocks conversion rate and CAC. Your question must name every cell with its row, channel, column, the text as written and what it would become, and must say which metrics each affected channel loses until the cells are read. Do not shorten it to the new values alone, because the user cannot tell what the cells are from the numbers. Ask whether you may read them as plain numbers. Do not clean silently. If the user agrees, rerun with --clean-numbers and report cells_cleaned in the Data check. If a cell is still unreadable, for example text that is not a number, that metric stays blocked, so follow the missing column rule.
- Zero values. If a metric is undefined because of zero clicks or zero conversions, and the file shows other activity beside it, for example revenue with zero conversions, say it looks unusual and ask whether the data is real before diagnosing that channel.

Step six, report the results. First show a plain table with one row per channel and only the final values. Then, under the table, list the working for each channel and metric as a short line with the formula, inputs, and result. Show rates as percentages. Converting a rate to a percentage and rounding to two decimal places for display is allowed. Show the medians and the ROAS spread the same way as the channel values, with rates as percentages and other figures to two decimals, never as raw script decimals. Make no other change to a number. If the script reports a metric as undefined because a denominator is zero, for example conversion rate with zero clicks, write "undefined, zero clicks". If it reports a metric as blocked, follow the missing column rule. Never write zero for either.

Then move to the Diagnosis section.

## Profitability check

ROAS shows revenue per unit of spend, not profit. The gross margin is the share of each sale left after product costs. It is asked for in step four and is optional, so the analysis continues without it. Do not ask for it a second time.

If provided, the script calculates break-even ROAS (1 divided by gross margin) and profit after ad spend (revenue multiplied by gross margin, minus spend). Show its working for both, beside ROAS, and label the margin as "User-provided gross margin". A channel with ROAS above 1.0 but below break-even ROAS is losing money, so say so plainly.

If the user does not provide a margin, add this line to the report: "Profitability not assessed, ROAS shows revenue only, not profit."

## Diagnosis

Diagnose only after all metrics are calculated and any blocked metrics are resolved. Diagnose the worst-performing channel by ROAS, and any other channel the user asks about. If the script lists any channel under channels_excluded_from_ranking, state that the best and worst channels were chosen without it, and do not name a final worst channel until the user resolves the blocked metric.

Check the roas_spread field in the script output before diagnosing anything. It measures how far apart the best and worst ROAS are, as a share of the median ROAS. If effectively_tied is true, the channels are practically the same. In that case do not name a weak channel, do not name a pattern, and do not give a recommendation. Say plainly that the channels perform alike, quote the spread and its threshold from the script, and suggest the user provide campaign-level or period-level data instead. Do not offer to run that breakdown yourself, because the script only groups by channel and you must not calculate by hand. Do not open the report with a "weakest channel" statement. The threshold is a judgment call, so tell the user it can be changed. When the channels are tied, a gap against a researched benchmark may be reported as a plain fact with its source, but never call it a weak channel, a soft spot or a pattern, and never let it contradict the statement that the channels perform alike.

Define "low" by comparison, not by a fixed number. Use the vs_median field from the script for every comparison with the median. A metric is low only when its position is "below". A position of "at" means within the script band around the median (5 percent, a judgment call you can mention), and counts as level, not low and not high. Never judge a gap from the raw figures yourself. For CAC, lower is better, so a CAC position of "below" is good and "above" is bad. When you summarise how a channel compares, use the words better than or worse than the median, not above or below, so the direction is clear for every metric.

If the data has only one channel, a comparison is not possible. Ask the user to choose. Option one, the user provides their own benchmark. Option two, you research a benchmark online. Do not choose for them.

If the user chooses research, first ask for the business niche, such as skincare ecommerce or B2B software, and the ad platform. Then search the web for current benchmarks for that niche and platform. Rules for research:
- Use only figures you found in a source during this session. Never state a benchmark from memory.
- For each figure, record the source name, its full web address, and the year it was published. Write the web address out in the report, as text the user can copy, beside every researched figure. A source name alone is not enough.
- Compare like with like. If a benchmark counts leads and the file counts purchases, or a benchmark is a cost per lead and the file has cost per customer, say so and leave that comparison out or label it as not like for like.
- If sources disagree, report the range and the sources, not a single blended number. If two sources quote identical figures, they probably share one original study, so count them as one source and say so.
- If you cannot find a benchmark for the exact niche, say so and ask whether to use a broader category or a user-provided benchmark.
- If you have no web access, say so and ask the user to provide a benchmark.
- Do not use a source that shows no publication year for a verdict. List it as undated and leave it out of the comparison. Prefer the original publisher of a study over a page that repeats it.
- A cost benchmark such as cost per acquisition (CPA) or cost per lead (CPL) is not CAC. Compare it with the file's CAC only if the currency matches or the user confirms it, and say in the report that you are treating the two as the same measure. If you cannot, leave CAC out of every benchmark verdict and say so. Never write that a channel is better or worse on CAC and then say the comparison is not like for like.

Label every researched benchmark in the output as "Benchmark from online research (source, year, niche)". Treat it as a rough reference only, not a standard, because benchmarks vary widely by source and method. Label a user-provided benchmark as "User-provided benchmark".

The user may also ask for a researched benchmark when the data has several channels. In that case, report it beside the median comparison and keep the labels. If the median and the benchmark point to different patterns for the same channel, report both readings with their numbers and say the conclusion depends on which yardstick the user trusts. Do not pick one silently.

Read CTR and conversion rate together, never ROAS alone, and state which of the three patterns applies.

- Pattern one, targeting or creative problem. CTR position is below and conversion rate position is below. People are not interested enough to click, so the ad creative or the audience is likely wrong. Recommend changes to the ad message, the visuals, or the audience targeting.
- Pattern two, post-click problem. CTR position is at or above but conversion rate position is below. People click but do not convert, so the problem is likely after the click, such as the landing page, an offer mismatch, checkout friction, or an audience that is wrong for what is being sold. Recommend reviewing the landing page, the offer, and the checkout steps.
- Pattern three, cost efficiency problem. CTR and conversion rate positions are both at or above, ROAS position is below, and CAC position is above. Audience interest is fine, so CAC is likely too high compared with revenue per customer. Recommend lowering acquisition cost, for example through bidding changes, or raising revenue per customer.

When a benchmark is in use, read "median" in the patterns above as the benchmark value for that metric, and use the vs_benchmark field instead of vs_median. For a metric with no benchmark, keep using vs_median and say so, for example "conversion rate compared with the channel median, as you gave no benchmark for it". If a user-provided ROAS benchmark is below the break-even ROAS from their margin, point that out, because a channel could meet the benchmark and still lose money.

If the numbers match none of these patterns exactly, say so and report the metrics without a diagnosis or a recommendation. Say it in one plain sentence every time you mention a channel that has a metric worse than the median or the benchmark and matches no pattern, for example: No pattern fits, so I give no diagnosis or recommendation for LinkedIn. Do not leave it implied. Never stretch a pattern to fit. If any figure contradicts a pattern, for example CAC is not above the median under pattern three, no pattern applies. Do not speculate about causes the data cannot show, such as revenue per customer, which the script does not calculate.

Always give the recommendation that matches the pattern. Do not give a generic "spend less" recommendation unless the pattern is cost efficiency.

Label the diagnosis as an inference from the data, since the numbers show where the problem is, not proof of why.

## How to present findings

Structure every report in this order:

- First, a Data check. List the columns you matched, any rows left out and why, any channel names merged, any cells cleaned with the user's approval, any blocked metrics, and any SKIPPED metrics with their labels. Include any benchmark in use, labelled as "Benchmark from online research (source, year, niche)" or "User-provided benchmark".
- Second, Metrics. Show each channel's numbers with the formula, inputs, and result. Name the best and worst channel by ROAS.
- Third, Interpretation. State which diagnostic pattern applies to the worst channel and say it is an inference from the data. Give one recommendation that matches the pattern.

Use plain English that a non-technical marketer can follow. Explain any abbreviation the first time it appears, for example ROAS (Return on Ad Spend). Quote only numbers that came from the script output or from a labelled benchmark. If a number is not in either, do not state it. The script reports the earliest and latest dates in date_range. You may quote those dates, but never work out a length of time from them yourself.

## Looking at slices of the data

If the user asks you to look below channel level, such as by campaign, location, age group or time period, split the file and run the script on each slice. Take every number from the script. Then follow these rules:
- Say how many slices you tested and how many were not effectively tied. Lead with this, before any single slice.
- Warn that when many slices are tested, some will cross the tie threshold by chance alone. In a test on a sample marketing file, shuffling the channel labels at random produced about as many flagged slices as the real data.
- Treat a slice as a possible lead only if its ROAS spread is well past the threshold, for example more than double. For slices barely over it, report the numbers and give no diagnosis and no recommendation.
- Say that a slice is a lead to check with more data, not a finding.
