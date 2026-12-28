"""Calculates marketing channel metrics from a CSV file and prints JSON.

Usage:
  python calculate_metrics.py data.csv
Options (all optional, each can be repeated where it makes sense):
  --margin 0.4                  gross margin as a decimal or a percent, for profitability
  --map spend=cost              tell the script which column holds a standard column
  --merge "Facebook Ads=Meta"   treat one channel name as another
  --benchmark ctr=2%            compare channels with a benchmark (roas, ctr, conversion_rate, cac)
  --clean-numbers               read cells like "$233.62", "1,180.40" or "391 clicks" as numbers,
                                and list every cell it changed
"""
import csv
import sys
import json
import math
import re
import statistics

NUMERIC_COLUMNS = ["spend", "impressions", "clicks", "conversions", "revenue"]

FORMULAS = {
    "roas": ("revenue", "spend"),
    "ctr": ("clicks", "impressions"),
    "conversion_rate": ("conversions", "clicks"),
    "cac": ("spend", "conversions"),
}

# For ROAS, CTR and conversion rate a higher value is better. For CAC, lower is better.
HIGHER_IS_BETTER = {"roas": True, "ctr": True, "conversion_rate": True, "cac": False}
RATE_METRICS = ("ctr", "conversion_rate")

TIE_THRESHOLD = 0.10
AT_MEDIAN_BAND = 0.05
MAX_LISTED = 50

# A plain number, optionally with a currency symbol in front, thousands commas,
# and a trailing word such as "clicks" or "USD". Nothing else is accepted.
CLEAN_PATTERN = re.compile(r"^[$€£₦¥]?\s*(-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)\s*[A-Za-z]*$")


class UsageError(Exception):
    pass


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = [c.strip().lower() for c in (reader.fieldnames or [])]
        rows = []
        for number, raw in enumerate(reader, start=2):
            row = {"_row": number}
            for key, value in raw.items():
                if key:
                    row[key.strip().lower()] = (value or "").strip()
            rows.append(row)
    return columns, rows


def to_number(text):
    if "_" in text:
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    if not math.isfinite(value):
        return None
    return value


def cleaned_number(text):
    match = CLEAN_PATTERN.match(text.strip())
    if not match:
        return None
    return float(match.group(1).replace(",", ""))


def read_cell(text, clean):
    """Returns (value, was_cleaned). value is None if the cell cannot be read."""
    value = to_number(text)
    if value is not None:
        return value, False
    if clean:
        value = cleaned_number(text)
        if value is not None:
            return value, True
    return None, False


def fmt_amount(value):
    """Counts print as whole numbers, amounts to two decimals, both with thousands commas."""
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


def fmt_result(metric, value):
    if metric in RATE_METRICS:
        return f"{value * 100:.2f}%"
    return f"{value:.2f}"


def tidy(name):
    return " ".join(name.split())


def name_key(name):
    return tidy(name).casefold()


def group_by_channel(rows, columns, clean, merges):
    present = [c for c in NUMERIC_COLUMNS if c in columns]
    groups = {}
    variants = {}
    rows_per_key = {}
    merge_log = {}
    skipped = {"rows": 0, "row_numbers": [], "totals": {c: 0.0 for c in present}}
    unreadable = []
    unreadable_total = 0
    cleaned = []
    cleaned_total = 0

    for row in rows:
        raw = row.get("channel", "")
        name = tidy(raw)
        if not name:
            skipped["rows"] += 1
            if len(skipped["row_numbers"]) < MAX_LISTED:
                skipped["row_numbers"].append(row["_row"])
            for c in present:
                value, _ = read_cell(row.get(c, ""), clean)
                if value is not None:
                    skipped["totals"][c] += value
            continue

        if name_key(name) in merges:
            target, typed = merges[name_key(name)]
            entry = merge_log.setdefault(name_key(name), {"from": name, "into": target, "rows": 0})
            entry["rows"] += 1
            key = name_key(target)
            groups.setdefault(key, {
                "name": target,
                "totals": {c: 0.0 for c in present},
                "bad_cells": {c: 0 for c in present},
            })
        else:
            key = name_key(name)
            groups.setdefault(key, {
                "name": name,
                "totals": {c: 0.0 for c in present},
                "bad_cells": {c: 0 for c in present},
            })
            variants.setdefault(key, {})
            variants[key][raw] = variants[key].get(raw, 0) + 1

        rows_per_key[key] = rows_per_key.get(key, 0) + 1
        group = groups[key]

        for c in present:
            text = row.get(c, "")
            value, was_cleaned = read_cell(text, clean)
            if value is None:
                group["bad_cells"][c] += 1
                unreadable_total += 1
                if len(unreadable) < MAX_LISTED:
                    unreadable.append({
                        "row": row["_row"],
                        "channel_as_written": raw,
                        "column": c,
                        "value": text,
                        "readable_with_clean_numbers": cleaned_number(text) is not None,
                        "would_read_as": cleaned_number(text),
                    })
            else:
                group["totals"][c] += value
                if was_cleaned:
                    cleaned_total += 1
                    if len(cleaned) < MAX_LISTED:
                        cleaned.append({
                            "row": row["_row"],
                            "channel_as_written": raw,
                            "column": c,
                            "original": text,
                            "read_as": value,
                        })

    # Display name: the name the user typed in --merge if there is one, otherwise
    # the most common spelling of each channel, tidied.
    typed_targets = {name_key(m[0]): m[0] for m in merges.values()}
    channels = {}
    rows_per_channel = {}
    name_variants = {}
    for key, group in groups.items():
        spellings = variants.get(key, {})
        typed_target = typed_targets.get(key)
        if typed_target:
            display = typed_target
        elif spellings:
            # Most common spelling. On a tie, prefer one that is not all lower case.
            best = max(
                spellings.items(),
                key=lambda item: (item[1], item[0] != item[0].lower()),
            )[0]
            display = tidy(best)
        else:
            display = group["name"]
        channels[display] = {"totals": group["totals"], "bad_cells": group["bad_cells"]}
        rows_per_channel[display] = rows_per_key.get(key, 0)
        if len(spellings) > 1:
            name_variants[display] = [
                {"as_written": spelling, "rows": count}
                for spelling, count in spellings.items()
            ]

    # Report merges using display names.
    merges_applied = []
    display_by_key = {name_key(d): d for d in channels}
    for old_key, entry in merge_log.items():
        merges_applied.append({
            "from": entry["from"],
            "into": display_by_key.get(name_key(entry["into"]), entry["into"]),
            "rows": entry["rows"],
        })

    missing_columns = [c for c in NUMERIC_COLUMNS if c not in columns]
    info = {
        "rows_per_channel": rows_per_channel,
        "channel_name_variants_merged": name_variants,
        "merges_applied": merges_applied,
        "skipped_no_channel": skipped,
        "cells_not_readable": {
            "total": unreadable_total,
            "listed": unreadable,
            "listing_capped_at": MAX_LISTED,
        },
        "cells_cleaned": {
            "total": cleaned_total,
            "listed": cleaned,
            "listing_capped_at": MAX_LISTED,
        },
    }
    return channels, missing_columns, info


def calculate_metrics(channels, missing_columns):
    results = {}
    for name, data in channels.items():
        totals = data["totals"]
        bad = data["bad_cells"]
        results[name] = {}

        for metric, (top, bottom) in FORMULAS.items():
            absent = [c for c in (top, bottom) if c in missing_columns]
            if absent:
                results[name][metric] = {
                    "status": "blocked",
                    "reason": "missing column: " + ", ".join(absent),
                }
                continue

            broken = [c for c in (top, bottom) if bad[c] > 0]
            if broken:
                reason = ", ".join(
                    f"{bad[c]} blank or invalid cells in {c}" for c in broken
                )
                results[name][metric] = {"status": "blocked", "reason": reason}
                continue

            if totals[bottom] == 0:
                results[name][metric] = {
                    "status": "undefined",
                    "reason": f"zero {bottom}",
                }
                continue

            value = round(totals[top] / totals[bottom], 6)
            results[name][metric] = {
                "status": "ok",
                "value": value,
                "formula": f"{top} divided by {bottom}",
                "inputs": {top: totals[top], bottom: totals[bottom]},
                "working": (
                    f"{metric.upper() if metric != 'conversion_rate' else 'Conversion rate'} = "
                    f"{top} divided by {bottom} = {fmt_amount(totals[top])} divided by "
                    f"{fmt_amount(totals[bottom])} = {fmt_result(metric, value)}"
                ),
            }
    return results


def add_profitability(channels, results, margin):
    for name, data in channels.items():
        totals = data["totals"]
        roas = results[name]["roas"]
        if roas["status"] != "ok":
            for key in ("break_even_roas", "profit_after_ad_spend"):
                results[name][key] = {
                    "status": roas["status"],
                    "reason": "ROAS is " + roas["status"] + ": " + roas["reason"],
                }
            continue

        revenue = totals["revenue"]
        spend = totals["spend"]
        results[name]["break_even_roas"] = {
            "status": "ok",
            "value": round(1 / margin, 6),
            "formula": "1 divided by gross margin",
            "inputs": {"gross_margin": margin},
            "working": f"Break-even ROAS = 1 divided by gross margin = 1 divided by {margin:g} = {1 / margin:.2f}",
        }
        results[name]["profit_after_ad_spend"] = {
            "status": "ok",
            "value": round(revenue * margin - spend, 6),
            "formula": "revenue multiplied by gross margin, minus spend",
            "inputs": {"revenue": revenue, "gross_margin": margin, "spend": spend},
            "working": (
                f"Profit after ad spend = revenue multiplied by gross margin, minus spend = "
                f"{fmt_amount(revenue)} multiplied by {margin:g}, minus {fmt_amount(spend)} = "
                f"{round(revenue * margin - spend, 2):,.2f}"
            ),
        }


def summarize(results):
    medians = {}
    for metric in FORMULAS:
        values = [
            r[metric]["value"] for r in results.values() if r[metric]["status"] == "ok"
        ]
        if len(values) >= 2:
            medians[metric] = {
                "value": round(statistics.median(values), 6),
                "channels_used": len(values),
            }
        else:
            medians[metric] = None

    ranked = [
        (r["roas"]["value"], name)
        for name, r in results.items()
        if r["roas"]["status"] == "ok"
    ]
    best = max(ranked)[1] if ranked else None
    worst = min(ranked)[1] if ranked else None
    excluded = [name for name, r in results.items() if r["roas"]["status"] != "ok"]
    return medians, best, worst, excluded


def roas_spread(results, medians):
    """How far apart the best and worst ROAS are, as a share of the median ROAS.
    If the spread is under TIE_THRESHOLD (10 percent, a judgment call), the
    channels are reported as effectively tied."""
    values = [r["roas"]["value"] for r in results.values() if r["roas"]["status"] == "ok"]
    median = medians.get("roas")
    if len(values) < 2 or not median or median["value"] == 0:
        return None
    spread = (max(values) - min(values)) / median["value"]
    return {
        "value": round(spread, 6),
        "formula": "(best ROAS minus worst ROAS) divided by median ROAS",
        "threshold": TIE_THRESHOLD,
        "effectively_tied": spread < TIE_THRESHOLD,
    }


def position_of(diff):
    if abs(diff) <= AT_MEDIAN_BAND:
        return "at"
    return "above" if diff > 0 else "below"


def verdict_of(metric, position):
    """better, worse or level. For CAC, below the reference is better."""
    if position == "at":
        return "level"
    better = (position == "above") == HIGHER_IS_BETTER[metric]
    return "better" if better else "worse"


def compare(results, references, source_label):
    """For each channel and metric that has a reference value, how far the channel
    sits from it, as a share of the reference. Within AT_MEDIAN_BAND (5 percent,
    a judgment call) counts as 'at'. Otherwise 'below' or 'above'. The verdict
    field says better, worse or level, with CAC read the right way round."""
    out = {}
    for name, r in results.items():
        out[name] = {}
        for metric in FORMULAS:
            ref = references.get(metric)
            if ref is None:
                continue
            ref_value = ref["value"] if isinstance(ref, dict) else ref
            if r[metric]["status"] != "ok" or not ref_value:
                out[name][metric] = None
                continue
            diff = (r[metric]["value"] - ref_value) / ref_value
            position = position_of(diff)
            out[name][metric] = {
                source_label: ref_value,
                "difference_from_" + source_label: round(diff, 6),
                "position": position,
                "verdict": verdict_of(metric, position),
            }
    return out


def vs_median(results, medians):
    out = compare(results, medians, "median")
    for name in results:
        for metric in FORMULAS:
            out[name].setdefault(metric, None)
    return out


DATE_COLUMNS = ("date", "start_date", "end_date")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def date_range(columns, rows):
    """Earliest and latest value of each date column, only for dates written as YYYY-MM-DD.
    The script reports the dates as written and never works out a length of time."""
    out = {}
    for column in DATE_COLUMNS:
        if column not in columns:
            continue
        values = [row.get(column, "")[:10] for row in rows if ISO_DATE.match(row.get(column, ""))]
        if values:
            out[column] = {"earliest": min(values), "latest": max(values), "rows_with_date": len(values)}
    return out or None


def apply_mapping(columns, rows, mapping):
    reverse = {actual: standard for standard, actual in mapping.items()}
    columns = [reverse.get(c, c) for c in columns]
    rows = [{reverse.get(k, k): v for k, v in row.items()} for row in rows]
    return columns, rows


def fail(message):
    print(json.dumps({"error": message}, indent=2))
    sys.exit(1)


USAGE = (
    "Use: python calculate_metrics.py data.csv [--margin 0.4] [--map spend=cost] "
    "[--merge \"Facebook Ads=Meta\"] [--benchmark ctr=2%] [--clean-numbers]"
)


def parse_benchmark(text):
    if "=" not in text:
        raise UsageError("A benchmark needs a metric and a value, for example --benchmark roas=2.0. " + USAGE)
    metric, raw = text.split("=", 1)
    metric = metric.strip().lower().replace(" ", "_")
    raw = raw.strip()
    if metric not in FORMULAS:
        raise UsageError("Unknown benchmark metric '" + metric + "'. Use one of: " + ", ".join(FORMULAS) + ".")
    percent = raw.endswith("%")
    try:
        number = float(raw[:-1] if percent else raw)
    except ValueError:
        raise UsageError("Could not read the benchmark value '" + raw + "' for " + metric + ".")
    if not math.isfinite(number) or number <= 0:
        raise UsageError("A benchmark must be a number above zero.")
    if metric == "cac":
        if percent:
            raise UsageError("A CAC benchmark is an amount of money, not a percent.")
        return metric, number
    if metric == "roas":
        return metric, number / 100 if percent else number
    # CTR and conversion rate are shares. Require a clear form so 2 is never read as 200 percent.
    if percent:
        return metric, number / 100
    if number >= 1:
        raise UsageError(
            "Write the " + metric + " benchmark with a percent sign, for example "
            + metric + "=2%, or as a decimal below 1, for example " + metric + "=0.02."
        )
    return metric, number


def parse_args(argv):
    opts = {"path": None, "margin": None, "mapping": {}, "merges": {}, "benchmarks": {}, "clean": False}
    i = 0
    try:
        while i < len(argv):
            arg = argv[i]
            if arg == "--margin":
                raw = argv[i + 1].strip()
                opts["margin"] = float(raw[:-1]) / 100 if raw.endswith("%") else float(raw)
                i += 2
            elif arg == "--map":
                standard, actual = argv[i + 1].split("=", 1)
                opts["mapping"][standard.strip().lower()] = actual.strip().lower()
                i += 2
            elif arg == "--merge":
                old, new = argv[i + 1].split("=", 1)
                if not tidy(old) or not tidy(new):
                    raise UsageError("--merge needs two channel names, for example --merge \"Facebook Ads=Meta\".")
                opts["merges"][name_key(old)] = (tidy(new), tidy(old))
                i += 2
            elif arg == "--benchmark":
                metric, value = parse_benchmark(argv[i + 1])
                opts["benchmarks"][metric] = value
                i += 2
            elif arg == "--clean-numbers":
                opts["clean"] = True
                i += 1
            elif arg.startswith("--"):
                raise UsageError("Unknown option " + arg + ". " + USAGE)
            else:
                opts["path"] = arg
                i += 1
    except UsageError as error:
        fail(str(error))
    except (IndexError, ValueError):
        fail("Could not read the options. " + USAGE)
    if opts["path"] is None:
        fail("No data file given. " + USAGE)
    margin = opts["margin"]
    if margin is not None and not 0 < margin <= 1:
        fail("Gross margin must be a decimal above 0 and up to 1, for example 0.4 for 40 percent.")
    return opts


def main():
    opts = parse_args(sys.argv[1:])
    try:
        columns, rows = read_rows(opts["path"])
    except OSError as error:
        fail("Could not open the file: " + str(error))
    except UnicodeDecodeError:
        fail("The file could not be read as text. Save it as a CSV with UTF-8 encoding and try again.")
    except csv.Error as error:
        fail("The file is not a readable CSV: " + str(error))

    if not columns:
        fail("The file is empty. Check that the export finished and send the file again.")
    columns, rows = apply_mapping(columns, rows, opts["mapping"])
    if "channel" not in columns:
        fail("No channel column found. Columns in the file: " + ", ".join(columns))
    if not rows:
        fail("The file has a header row but no data rows, so there is nothing to analyse. "
             "Check that the export finished and send the file again.")

    channels, missing_columns, info = group_by_channel(rows, columns, opts["clean"], opts["merges"])
    if not channels:
        fail("None of the " + str(len(rows)) + " data rows has a channel name, so nothing can be grouped.")

    warnings = []
    merged_from = {name_key(m["from"]) for m in info["merges_applied"]}
    for old_key, (new, old) in opts["merges"].items():
        if old_key not in merged_from:
            warnings.append("--merge: no rows were found with the channel name '" + old + "', so nothing was merged.")

    results = calculate_metrics(channels, missing_columns)
    margin = opts["margin"]
    if margin is not None:
        add_profitability(channels, results, margin)
    medians, best, worst, excluded = summarize(results)

    benchmarks = opts["benchmarks"]
    output = {
        "columns_found": columns,
        "missing_columns": missing_columns,
        "rows_read": len(rows),
        "rows_per_channel": info["rows_per_channel"],
        "rows_skipped_no_channel": info["skipped_no_channel"]["rows"],
        "skipped_no_channel": info["skipped_no_channel"],
        "channel_name_variants_merged": info["channel_name_variants_merged"],
        "merges_applied": info["merges_applied"],
        "cells_not_readable": info["cells_not_readable"],
        "cells_cleaned": info["cells_cleaned"],
        "clean_numbers_option_used": opts["clean"],
        "date_range": date_range(columns, rows),
        "gross_margin": margin,
        "channels": results,
        "medians": medians,
        "best_channel_by_roas": best,
        "worst_channel_by_roas": worst,
        "channels_excluded_from_ranking": excluded,
        "roas_spread": roas_spread(results, medians),
        "vs_median": vs_median(results, medians),
        "at_median_band": AT_MEDIAN_BAND,
        "benchmark": benchmarks or None,
        "vs_benchmark": compare(results, benchmarks, "benchmark") if benchmarks else None,
        "warnings": warnings,
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
