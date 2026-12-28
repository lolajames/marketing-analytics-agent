# Marketing Analytics Agent
An intelligent command-line agent powered by the Gemini API that analyzes marketing campaign performance, runs analytics calculations, and answers complex follow-up questions dynamically.
 
> **New:** I rebuilt this idea as a Python skill. See [Version 2](#version-2-marketing-channel-diagnosis-skill).
 
## Problem
Marketers deal with massive amounts of raw campaign metrics scattered across multiple platforms. Translating columns of raw numbers (spend, impressions, clicks, conversions, and revenue) into meaningful and actionable insights is time-consuming. Traditional analysis often requires static dashboards or rigid scripts that cannot adapt to custom inquiries or provide instant recommendations.
 
## Solution
This agent ingests campaign data from a CSV file and automates the analytical heavy lifting:
- Calculates core business performance metrics like **Click-Through Rate (CTR)**, **Conversion Rate**, **Customer Acquisition Cost (CAC)**, and **Return on Ad Spend (ROAS)**.
- Automatically flags underperforming marketing channels based on customizable ROAS thresholds.
- Generates a plain-English summary report of the best and worst performing channels with actionable recommendations.
- Engages in an interactive CLI session where users can ask follow-up questions (e.g., "Which channel had the highest number of conversions?" or "What would happen if we cut the TikTok budget by half?").
 
## Version 2: Marketing Channel Diagnosis Skill
I rebuilt the Node.js agent as a Python skill that runs inside an AI tool, to remove the need for a paid API key.
 
[View the skill on Agensi](https://www.agensi.io/skills/marketing-channel-diagnosis)
 
| Area | Version 1: Agent | Version 2: Skill |
|---|---|---|
| Language | JavaScript (Node.js) | Python (standard library) |
| AI setup | Gemini API with function calling | Runs inside an AI tool that can execute Python |
| API key | Required | Not required by the skill |
| Calculations | Done in code | Done in code, with working shown |
| Weak channels | Flagged using a ROAS threshold | Compared with the median or your targets, then diagnosed |
| User input | Follow-up questions | Asks for decisions before analysing |
 
**Trade-off:** Version 1 runs as its own command-line app. Version 2 is cheaper to set up, but depends on a separate AI tool, which may have its own costs.
 
### What it does
- Calculates ROAS, CTR, conversion rate and CAC using a script
- Checks profit after ad costs when you give your gross margin
- Diagnoses weak channels as a targeting, post-click or cost problem, with a matching fix
- Compares channels with each other, your own targets or researched benchmarks with source links
- Flags unusual data, such as zeros or fractional counts, and asks you to confirm it
 
### How it works
1. You upload a CSV file of campaign data.
2. The AI tool matches your columns to the required metrics and asks you to confirm any renamed ones.
3. It asks for your gross margin (optional) and what to compare against.
4. `calculate_metrics.py` does every calculation.
5. You get a report with the working, the weak channels and recommended fixes.
 
### Input
One row per channel per period, with these columns: `channel`, `spend`, `impressions`, `clicks`, `conversions`, `revenue`. A date column is optional.
 
### Skill files
```text
├── SKILL.md                      # Instructions and rules for the agent
├── scripts/
│   └── calculate_metrics.py      # All calculations, Python standard library only
└── examples/
    ├── sample_campaigns.csv
    ├── sample_missing_revenue.csv
    └── worked_example.md
```
 
### Run the calculations
```bash
python scripts/calculate_metrics.py data.csv --margin 40%
```
 
### Design choices
- All arithmetic is done in the script, never by the AI model.
- Missing data is blocked and division by zero is left undefined. Neither becomes zero.
- Channel names are grouped regardless of capital letters and extra spaces.
- Channels count as tied when the ROAS spread is under 10% of the median.
- A metric counts as level when it is within 5% of the comparison value.
- Facts are kept separate from interpretation, and each diagnosis is labelled as an inference.
 
### Requirements
An AI tool that can read files and run Python 3.8 or later. Web search is only needed for benchmark research. Tested in Claude.
 
### Limitations
- Tested on sample and synthetic data, not real ad accounts.
- It cannot fix tracking gaps or missing data.
- With only one channel, it needs your targets or researched figures.
- Report wording varies slightly between runs, but the numbers do not.
 
The sections below describe Version 1.
 
## Why an Agent?
A static dashboard displays charts but cannot answer new, unstructured follow-up questions. A simple script can calculate fixed ratios but requires code changes if the user wants to filter by different criteria or ask for business advice.
 
By contrast, this application runs a **Gemini function calling loop**. The Gemini model acts as the brain: it reads the user's natural language question, reasons about what information is required to answer it, selects the appropriate tool to call (and parameterizes it), receives the raw metrics response from the local environment, and synthesizes a final natural language answer.
 
## Architecture
```text
  ┌──────────────────┐
  │  data/           │
  │  campaigns.csv   │
  └────────┬─────────┘
           │ (raw csv read)
           ▼
  ┌──────────────────┐
  │  src/            │
  │  analytics.js    │ (calculates CTR, ROAS, CAC, etc. using pure functions)
  └────────┬─────────┘
           │ (aggregates data)
           ▼
  ┌──────────────────┐
  │  src/            │
  │  tools.js        │ (bridges analytics functions with Gemini schemas)
  └────────┬─────────┘
           │ (declares tool metadata and executes requests)
           ▼
  ┌──────────────────┐
  │  src/            │
  │  agent.js        │ (initializes Gemini Client & drives the loop)
  └────────┬─────────┘
           │ (requests tool execution / returns natural text responses)
           ▼
  ┌──────────────────┐
  │  CLI Interface   │
  │  (Interactive)   │ (displays initial report and prompts user query)
  └──────────────────┘
```
 
## Concepts Demonstrated
- **Agent/ADK (Gemini Function Calling)**: Implements native tool declarations and executes the request -> tool call -> tool result -> final answer loop to resolve queries dynamically.
- **Agent Skills**: Modularity via pure analytical capabilities mapped directly to tool interfaces, allowing the model to choose between summarizing overview data or isolating underperforming segments.
- **Security**:
  - Prevents API key exposure using `.env` environment variables and a robust `.gitignore` file.
  - Validates input (e.g., type coercion for thresholds) to prevent crashes on malformed inputs from the model.
 
## Setup Instructions
1. **Clone the repository** to your local machine.
2. Navigate to the project root and **run package installation**:
   ```bash
   npm install
   ```
3. **Get an API Key** from [Google AI Studio](https://aistudio.google.com/apikey).
4. Create a `.env` file in the project root containing your key:
   ```env
   GEMINI_API_KEY=your_key_here
   ```
5. **Run the agent**:
   ```bash
   npm start
   ```
 
## Project Structure
```text
├── .agents/skills/             # Skills used with Version 1 (campaign analysis, code review)
├── data/
│   └── campaigns.csv           # 30 rows of mock campaign data
├── src/                        # Version 1: Node.js agent
│   ├── agent.js                # Main entry point (Gemini client and interactive CLI loop)
│   ├── analytics.js            # Campaign metric calculations and CSV parser
│   └── tools.js                # Gemini function declarations and tool executor
├── SKILL.md                    # Version 2: skill instructions
├── scripts/
│   └── calculate_metrics.py    # Version 2: calculations
├── examples/                   # Version 2: sample data and worked example
├── .env.example                # Placeholder environment template
├── .gitignore
├── package.json
└── README.md
```
 
## Example Usage
```text
====================================================
Starting Marketing Analytics Agent...
====================================================
 
[Agent] Generating startup marketing performance report...
[Agent] Tool call requested: get_campaign_metrics with args: {}
[Agent] Tool execution successful.
[Agent] Tool call requested: find_underperforming_channels with args: {}
[Agent] Tool execution successful.
 
--- STARTUP MARKETING PERFORMANCE REPORT ---
Our recent campaign analysis reveals Email as the top-performing channel with an impressive ROAS of 2.82, while TikTok significantly underperforms with a ROAS of 0.51. For TikTok, both its Click-Through Rate (1%) and Conversion Rate (0%) are extremely low, indicating a fundamental issue. This suggests that the problem lies with either weak ad appeal failing to capture user interest or poor targeting reaching an irrelevant audience. To address this, we recommend a comprehensive review and overhaul of TikTok's ad creatives and audience targeting to ensure they resonate with potential customers and drive engagement.
--------------------------------------------
 
Ask a question (or type 'exit'): Which channel had the highest number of conversions?
 
[Agent] Sending query to Gemini...
[Agent] Tool call requested: get_campaign_metrics with args: {}
[Agent] Tool execution successful.
 
[Gemini]: Email had the highest number of conversions with 266.
 
Ask a question (or type 'exit'): exit
 
Goodbye!
```
 
*Note: percentages in the report above are rounded. TikTok's CTR is about 1.44% and its conversion rate about 0.39%.*
 
