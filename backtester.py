#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
backtester.py
Simple rolling-window backtester for Tavola del Cappuccino archive (cinquine)
- Reads an archive file with one cinquina per line (comma-separated 5 numbers)
- For each time t uses history[:t] to generate a predicted cinquina (5 nums)
  using the same scoring logic as elabora_previsione_frate
- Verifies prediction against the actual next cinquina history[t]
- Computes metrics: hit rates for >=2, >=3 numbers; average common numbers
- Compares against baseline random strategy (simulated)
- Optionally writes a detailed CSV with per-round predictions and results

Usage:
    python backtester.py --file archivio_bari.txt --window 20 --baseline-sims 100 --csv details.csv

Outputs a textual report and writes report_<timestamp>.txt
"""

import os
import sys
import argparse
import logging
import csv
from collections import Counter
from typing import List, Tuple, Optional
from datetime import datetime
import random

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("backtester")

# -------------------------- Utilities --------------------------


def load_archive(path: str) -> List[List[int]]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    hist = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            parts = [p for p in s.split(',') if p.strip().isdigit()]
            nums = [int(p) for p in parts]
            if len(nums) == 5:
                hist.append(sorted(nums))
    return hist


def compute_ritardi_and_freq(history: List[List[int]]) -> Tuple[dict, dict]:
    ritardi = {i: 0 for i in range(1, 91)}
    freq_ciclo = {i: 0 for i in range(1, 91)}

    for i in range(1, 91):
        trovato = False
        for r_idx, cinquina in enumerate(reversed(history)):
            if i in cinquina:
                ritardi[i] = r_idx
                trovato = True
                break
        if not trovato:
            ritardi[i] = len(history)

    limite_ciclo = max(0, len(history) - 18)
    for cinquina in history[limite_ciclo:]:
        for n in cinquina:
            freq_ciclo[n] += 1

    return ritardi, freq_ciclo


def generate_prediction_from_history(history: List[List[int]], k: int = 5) -> List[int]:
    """Generate a predicted cinquina (k numbers) from history using scoring logic similar to elabora_previsione_frate."""
    if not history:
        return sorted(random.sample(range(1, 91), k))

    ritardi, freq_ciclo = compute_ritardi_and_freq(history)
    ultima = history[-1]

    # build spie_counter: count numbers that followed shared numbers with ultima
    spie_counter = Counter()
    for i in range(len(history) - 1):
        if any(n in history[i] for n in ultima):
            for n_next in history[i + 1]:
                spie_counter[n_next] += 1

    scores = {}
    for i in range(1, 91):
        ic = (ritardi[i] + 1) * freq_ciclo[i]
        spia_weight = spie_counter[i] * 1.5
        score = ic + spia_weight
        # small bonus if linked by vertibile/diametrale/complementare heuristics
        # approximate: consider reversed digits as vertibile
        s = f"{i:02d}"
        try:
            rev = int(s[::-1])
        except ValueError:
            rev = None
        if rev and rev != i and rev <= 90:
            if rev in ultima:
                score += 3.0
        # diametrale and complementare
        diam = i + 45 if i <= 45 else i - 45
        comp = 91 - i
        if diam in ultima or comp in ultima:
            score += 2.0
        scores[i] = score

    candidates = sorted(range(1, 91), key=lambda x: scores[x], reverse=True)
    filtered = [n for n in candidates if n not in ultima]
    return sorted(filtered[:k])


def compare_prediction(pred: List[int], actual: List[int]) -> int:
    return len(set(pred) & set(actual))


def run_backtest(history: List[List[int]], window: int = 20, baseline_sims: int = 200,
                 csv_out: Optional[str] = None) -> dict:
    """Run rolling-window backtest and optionally write per-round CSV.

    Returns a report dict with aggregated metrics and detailed lists.
    """
    if len(history) < window + 1:
        raise ValueError("Not enough data for given window")

    results = []
    baseline_results = []
    preds_list = []
    actuals_list = []

    for t in range(window, len(history)):
        train = history[:t]
        actual = history[t]
        pred = generate_prediction_from_history(train)
        hits = compare_prediction(pred, actual)
        results.append(hits)
        preds_list.append(pred)
        actuals_list.append(actual)

        # baseline: simulate baseline_sims random predictions and average hits
        b_hits = 0
        for _ in range(baseline_sims):
            r = random.sample([x for x in range(1, 91) if x not in train[-1]], 5) if train else random.sample(range(1, 91), 5)
            b_hits += compare_prediction(r, actual)
        baseline_results.append(b_hits / baseline_sims)

    # aggregate
    total_rounds = len(results)
    avg_hits = sum(results) / total_rounds
    pct_at_least_2 = sum(1 for h in results if h >= 2) / total_rounds
    pct_at_least_3 = sum(1 for h in results if h >= 3) / total_rounds

    baseline_avg_hits = sum(baseline_results) / total_rounds
    baseline_pct_at_least_2 = sum(1 for v in baseline_results if v >= 2) / total_rounds

    report = {
        'rounds': total_rounds,
        'avg_hits': avg_hits,
        'pct_>=2': pct_at_least_2,
        'pct_>=3': pct_at_least_3,
        'baseline_avg_hits': baseline_avg_hits,
        'baseline_pct_>=2': baseline_pct_at_least_2,
        'detailed_hits': results,
        'baseline_hits': baseline_results,
        'predictions': preds_list,
        'actuals': actuals_list,
    }

    # write CSV with per-round details if requested
    if csv_out:
        try:
            with open(csv_out, 'w', newline='', encoding='utf-8') as csvf:
                writer = csv.writer(csvf)
                writer.writerow(['round_index', 'train_size', 'prediction', 'actual', 'hits', 'baseline_avg_hits'])
                start_t = window
                for idx in range(total_rounds):
                    t = start_t + idx
                    train_size = t
                    pred = report['predictions'][idx]
                    actual = report['actuals'][idx]
                    hits = report['detailed_hits'][idx]
                    baseline_avg = report['baseline_hits'][idx]
                    pred_str = ' '.join(f"{x:02d}" for x in pred)
                    actual_str = ' '.join(f"{x:02d}" for x in actual)
                    writer.writerow([idx, train_size, pred_str, actual_str, hits, f"{baseline_avg:.3f}"])
            logger.info(f"Detailed CSV written to {csv_out}")
            report['csv'] = csv_out
        except Exception:
            logger.exception("Failed to write CSV output")

    return report


def format_report(rep: dict, out_path: Optional[str] = None) -> str:
    lines = []
    lines.append("BACKTEST REPORT")
    lines.append("Generated: " + datetime.now().isoformat())
    lines.append("")
    lines.append(f"Rounds analysed: {rep['rounds']}")
    lines.append(f"Average hits (pred vs actual): {rep['avg_hits']:.3f}")
    lines.append(f"Pct rounds with >=2 hits: {rep['pct_>=2']*100:.2f}%")
    lines.append(f"Pct rounds with >=3 hits: {rep['pct_>=3']*100:.2f}%")
    lines.append("")
    lines.append("Baseline (random) average hits: {:.3f}".format(rep['baseline_avg_hits']))
    lines.append("Baseline pct rounds avg >=2 hits (simulated): {:.2f}%".format(rep['baseline_pct_>=2']*100))
    if 'csv' in rep:
        lines.append("")
        lines.append(f"Detailed CSV: {rep['csv']}")
    lines.append("")
    if out_path:
        lines.append(f"Report written to: {out_path}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Rolling-window backtester for cinquine')
    parser.add_argument('--file', '-f', required=True, help='Archive file path (one cinquina per line, comma-separated)')
    parser.add_argument('--window', '-w', type=int, default=20, help='Minimum window size to start backtesting')
    parser.add_argument('--baseline-sims', '-b', type=int, default=200, help='Number of baseline random sims per round')
    parser.add_argument('--out', '-o', default=None, help='Output report path (optional)')
    parser.add_argument('--csv', '-c', default=None, help='Optional CSV path to write per-round details')
    args = parser.parse_args(argv)

    history = load_archive(args.file)
    logger.info(f"Loaded {len(history)} cinquine from {args.file}")

    report = run_backtest(history, window=args.window, baseline_sims=args.baseline_sims, csv_out=args.csv)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_name = args.out or f"backtest_report_{timestamp}.txt"
    content = format_report(report, out_name)

    try:
        with open(out_name, 'w', encoding='utf-8') as f:
            f.write(content)
        print(content)
        logger.info(f"Backtest completed. Report saved to {out_name}")
    except Exception:
        logger.exception("Failed to write report file")
        print(content)


if __name__ == '__main__':
    main()
