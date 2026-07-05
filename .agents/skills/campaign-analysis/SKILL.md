---
name: campaign-analysis
description: Analyzes marketing campaign performance data to identify underperforming channels and generate actionable insights. Use when asked to review campaign data, calculate marketing metrics like CTR, ROAS, or CAC, or recommend budget reallocation.
---
# Campaign Analysis Skill

When analyzing marketing campaign data, follow these steps:

## Analysis checklist
1. Calculate core metrics per channel: CTR, conversion rate, CAC, ROAS
2. Compare channels against each other, not just against a fixed threshold
3. Identify the single best and single worst performing channel
4. Diagnose the root cause of underperformance by comparing CTR and conversion rate together, not ROAS alone:
   - Low CTR + low conversion rate: the ad creative or targeting is likely wrong - people aren't interested enough to click
   - Reasonable CTR + very low conversion rate: people are clicking but not converting - the problem is likely after the click (landing page, offer mismatch, checkout friction, or wrong audience for what's being sold)
   - Good CTR and conversion rate but still low ROAS: the issue is cost efficiency (CAC too high relative to revenue per customer), not audience interest
5. State which of these three patterns applies to the worst-performing channel, and recommend a fix that matches the actual cause, not a generic "spend less" recommendation

## How to present findings
- Lead with the recommendation, then support it with the numbers
- Use plain English, avoid jargon a non-technical marketer wouldn't know
- Always ground claims in actual tool output, never estimate or guess numbers
