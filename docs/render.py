"""Build the GitHub Pages site and the technical paper from benchmark JSON."""

from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks" / "results.json"
DOCS = ROOT / "docs"
SITE = "https://aashish000000.github.io/CPS3440-Stock-Algorithm-Analyzer/"

DEMO = """Source: data/SP500_Historical_Data.csv
Tickers compared: 472
Best buy/sell window for AAPL (6573 closes, 2000-01-03 through 2026-02-20)
  brute_force          O(n^2)           8364.118 ms   buy 2002-10-08 at $0.20, sell 2025-12-02 at $285.92, profit $285.72 per share (142,860.00%)
  divide_and_conquer   O(n log n)          9.029 ms   buy 2002-10-08 at $0.20, sell 2025-12-02 at $285.92, profit $285.72 per share (142,860.00%)
  kadane               O(n)                2.487 ms   buy 2002-10-08 at $0.20, sell 2025-12-02 at $285.92, profit $285.72 per share (142,860.00%)
  Maximum-subarray algorithms agree.

Top 10 movers by buy-and-hold return
  full_sort            O(n log n)          0.114 ms
  binary_heap          O(n log k)          0.122 ms
  quickselect          O(n) average        0.231 ms
  Top-K algorithms agree.
   1. NVDA     210,811.11%
   2. MNST     209,300.00%
   3. AXON     94,228.26%
   4. DECK     79,026.66%
   5. TPL      75,639.39%
   6. NFLX     65,458.33%
   7. ODFL     42,748.93%
   8. TSCO     33,000.00%
   9. AAPL     31,397.61%
  10. AVGO     29,079.82%
"""


def load() -> dict:
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def fmt_ms(value: float, projected: bool = False) -> str:
    label = f"{value / 3_600_000:.1f} h" if value >= 3_600_000 else (
        f"{value / 60_000:.1f} min" if value >= 60_000 else (
            f"{value / 1000:.2f} s" if value >= 1000 else f"{value:.3f} ms"
        )
    )
    return label + (" projected" if projected else "")


def fmt_ops(value: int) -> str:
    if value >= 1_000_000_000:
        return f"{value:.3e}"
    return f"{value:,}"


def window_row(results: dict, name: str, size: int) -> dict:
    return results["max_subarray"]["algorithms"][name][str(size)]


def top_row(results: dict, name: str, order: str, size: int) -> dict:
    return results["top_k"]["algorithms"][name][order][str(size)]


def clock(row: dict) -> str:
    if row.get("executed"):
        return fmt_ms(row["median_ms"])
    if "predicted_median_ms" in row:
        return fmt_ms(row["predicted_median_ms"], projected=True)
    return "not timed"


def slope(results: dict, name: str, small: int, large: int) -> str:
    left = window_row(results, name, small)
    right = window_row(results, name, large)
    if not (left.get("executed") and right.get("executed")):
        return "n/a"
    if left["median_ms"] <= 0 or right["median_ms"] <= 0:
        return "n/a"
    value = math.log(right["median_ms"] / left["median_ms"]) / math.log(large / small)
    return f"{value:.2f}"


def top_slope(results: dict, name: str, small: int, large: int) -> str:
    left = top_row(results, name, "random", small)
    right = top_row(results, name, "random", large)
    if left["median_ms"] <= 0 or right["median_ms"] <= 0:
        return "n/a"
    value = math.log(right["median_ms"] / left["median_ms"]) / math.log(large / small)
    return f"{value:.2f}"


STYLE = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Source Sans 3", "Segoe UI", sans-serif; color: #1c2430; background: #f6f4ef; line-height: 1.55; }
header.site { background: #14342b; color: #f6f4ef; padding: 28px 20px 18px; }
header.site h1 { margin: 0 0 6px; font-family: Georgia, serif; font-weight: 600; font-size: 1.8rem; }
header.site p { margin: 0; max-width: 760px; }
nav { position: sticky; top: 0; background: #102820; padding: 8px 12px; z-index: 2; }
nav a { color: #e7f2ec; text-decoration: none; margin: 4px 9px 4px 0; display: inline-block; font-size: 0.92rem; }
nav a:hover { text-decoration: underline; }
main { max-width: 980px; margin: 0 auto; padding: 8px 20px 64px; }
section { padding-top: 22px; }
h2 { font-family: Georgia, serif; font-size: 1.55rem; border-bottom: 1px solid #d5d0c6; padding-bottom: 4px; }
h3 { font-family: Georgia, serif; font-size: 1.15rem; margin-bottom: 6px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0 18px; background: white; font-size: 0.95rem; }
th, td { border-bottom: 1px solid #e4dfd4; text-align: left; padding: 6px 8px; vertical-align: top; }
th { background: #e7efe9; }
pre { background: #12211c; color: #f3f7f4; padding: 12px 14px; overflow-x: auto; font-size: 0.86rem; line-height: 1.4; }
code { font-family: "IBM Plex Mono", ui-monospace, monospace; }
img.figure { width: 100%; max-width: 760px; background: white; border: 1px solid #e4dfd4; }
img.qr { width: 180px; height: auto; background: white; border: 1px solid #e4dfd4; }
.note { font-size: 0.92rem; color: #3d4a44; }
a { color: #0f5c4c; }
"""

PAPER_STYLE = """
@page { size: letter; margin: 0.8in; }
body { font-family: Georgia, "Times New Roman", serif; color: #1a1a1a; font-size: 11pt; line-height: 1.38; max-width: 7.1in; margin: 0.4in auto; }
h1 { font-size: 16pt; text-align: center; margin-bottom: 4px; }
.authors, .meta { text-align: center; margin: 0; font-size: 11pt; }
h2 { font-size: 13pt; margin-top: 16px; }
h3 { font-size: 11.5pt; margin-bottom: 4px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9.5pt; }
th, td { border: 1px solid #bbb; padding: 3px 5px; text-align: left; }
th { background: #f0f0f0; }
pre { font-family: "Courier New", monospace; font-size: 8.5pt; background: #f7f7f7; padding: 6px; white-space: pre-wrap; }
img { width: 88%; display: block; margin: 8px auto 2px; }
p.caption { font-size: 9.5pt; margin: 0 0 10px; color: #333; }
p { margin: 0.45em 0; }
h2, h3 { break-after: avoid; }
table, img, pre { break-inside: avoid; }
table, img { break-after: avoid; }
"""


def window_table(results: dict) -> str:
    sizes = results["sizes"]
    header = "".join(f"<th>{size:,}</th>" for size in sizes)
    rows = []
    for name in ("brute_force", "divide_and_conquer", "kadane"):
        cells = []
        for size in sizes:
            row = window_row(results, name, size)
            cells.append(f"<td>{html.escape(clock(row))}<br>ops {fmt_ops(row['operations'])}</td>")
        rows.append(f"<tr><td>{name.replace('_', ' ')}</td>{''.join(cells)}</tr>")
    return f"<table><thead><tr><th>Algorithm</th>{header}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def top_table(results: dict, order: str) -> str:
    sizes = results["sizes"]
    header = "".join(f"<th>{size:,}</th>" for size in sizes)
    rows = []
    for name in ("full_sort", "binary_heap"):
        cells = []
        for size in sizes:
            row = top_row(results, name, order, size)
            cells.append(
                f"<td>{html.escape(fmt_ms(row['median_ms']))}<br>comps {fmt_ops(row['operations'])}</td>"
            )
        rows.append(f"<tr><td>{name.replace('_', ' ')}</td>{''.join(cells)}</tr>")
    return f"<table><thead><tr><th>Algorithm</th>{header}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def build_site(results: dict) -> str:
    k = results["top_k"]["k"]
    trials = results["trials"]
    changes = results["source_changes"]
    moves = results["source_moves"]
    growth = (
        f"From 1,000 to 10,000 records the measured exponents were "
        f"{slope(results, 'brute_force', 1000, 10000)} for brute force (model 2), "
        f"{slope(results, 'divide_and_conquer', 1000, 10000)} for divide and conquer (model about 1.2), and "
        f"{slope(results, 'kadane', 1000, 10000)} for Kadane (model 1). "
        f"From 1,000 to 1,000,000 the sort exponent was {top_slope(results, 'full_sort', 1000, 1000000)} "
        f"and the heap exponent was {top_slope(results, 'binary_heap', 1000, 1000000)}."
    )
    brute_10k = window_row(results, "brute_force", 10000)
    kadane_10k = window_row(results, "kadane", 10000)
    ratio = brute_10k["median_ms"] / kadane_10k["median_ms"] if kadane_10k["median_ms"] else 0
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stock Market Algorithm Analyzer</title>
<style>{STYLE}</style>
</head>
<body>
<header class="site">
<h1>Historical Stock Market Algorithm Analyzer</h1>
<p>CPS 3440 group project. Three maximum-subarray algorithms and two Top-K algorithms, measured on the downloaded Kaggle S&amp;P 500 CSV.</p>
</header>
<nav>
<a href="#home">Home</a>
<a href="#problem">Problem</a>
<a href="#dataset">Dataset</a>
<a href="#solution">Solution</a>
<a href="#algorithms">Algorithms</a>
<a href="#complexity">Complexity</a>
<a href="#results">Results</a>
<a href="#demo">Demo</a>
<a href="#technologies">Technologies</a>
<a href="#team">Team</a>
<a href="#resources">Resources</a>
</nav>
<main>
<section id="home">
<h2>Home</h2>
<p>This project asks a trading question with algorithms from an analysis course. Given daily adjusted closes, what single buy and later sell would have made the most money per share, and which records were the largest movers? We answer the first question with brute force, divide and conquer, and Kadane's scan. We answer the second with a full sort and a size-K heap. The command-line tool checks that the algorithms agree. The benchmark then times them at 1,000, 10,000, 100,000, and 1,000,000 records drawn from the market file.</p>
<p>On Apple, across 6,573 closes from 3 January 2000 through 20 February 2026, every maximum-subarray algorithm returns the same window: buy on 8 October 2002 at $0.20 and sell on 2 December 2025 at $285.92, a profit of $285.72 per share. Among 472 stocks in the downloaded Kaggle file, NVDA has the largest buy-and-hold return, 210,811.11 percent.</p>
<p>The write-up of pseudocode, proofs, and case-by-case bounds is in <a href="algorithms.md">algorithms.md</a>. The technical paper is <a href="paper.html">paper.html</a> (<a href="paper.pdf">PDF</a>). Slides are in the repository under <code>presentation/</code>.</p>
<p><img class="qr" src="assets/site-qr.png" alt="QR code for the GitHub Pages site"><br><span class="note">QR code for this site: {html.escape(SITE)}</span></p>
</section>
<section id="problem">
<h2>Problem</h2>
<p>Let the adjusted closes be P[0], P[1], …, P[n]. Define the daily change A[i] = P[i+1] − P[i]. The sum of A[start] through A[end] equals P[end+1] − P[start]. The best buy/sell window is a maximum subarray of A. If every subarray is negative, the best decision is not to trade.</p>
<p>Top-K takes a list of scored records and returns the K best. The order is higher score first. Equal scores break toward the earlier name, so sort and heap can be compared exactly. In the product run, a record is one stock's buy-and-hold return. In the scaling study, a record is one daily move, because the file has more than a million of those and 472 stocks.</p>
</section>
<section id="dataset">
<h2>Dataset</h2>
<p>The measurements were run on the downloaded <a href="https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data">Kaggle S&amp;P 500 OHLC file</a>. The original filename is SP500_Historical_Data.csv. Columns are Ticker, Date, Open, High, Low, Close, Adj Close, and Volume. The file has 2,703,531 rows, 472 tickers, and dates from 2000-01-03 through 2026-02-20. <code>--fetch</code> is an optional Yahoo Finance fallback and was not used for these measurements.</p>
<p>The benchmark file has {changes:,} daily changes and {moves:,} scored daily moves, from those 472 constituents, 3 January 2000 through 20 February 2026. Adjusted close is stored as an integer number of micro-dollars. The algorithms therefore compare identical integers, not rounded floats.</p>
<p>Prefixes of that pool are the 1K, 10K, 100K, and 1M record inputs. The same prefix is reused for every trial, so the spread across trials is measurement noise rather than a new random draw.</p>
</section>
<section id="solution">
<h2>Solution</h2>
<p>The program is a standard-library Python package, <code>analyzer</code>. <code>prices.py</code> loads the CSV and turns closes into changes. <code>max_subarray.py</code> holds the three window algorithms. <code>top_k.py</code> holds the sort and the heap. <code>__main__.py</code> is the command-line tool. <code>benchmark.py</code> runs the scaling study.</p>
<pre><code>python3 -m analyzer data/SP500_Historical_Data.csv --ticker AAPL --k 10
python3 -m analyzer.benchmark --data data/SP500_Historical_Data.csv</code></pre>
<p>A correct window is not only the largest sum. It is the earliest such window. All three window routines share that rule, and the unit tests include the CLRS example, all-negative arrays, and random arrays where the three answers must match. Sort and heap are checked the same way, including ties.</p>
</section>
<section id="algorithms">
<h2>Algorithms</h2>
<h3>Brute force, Θ(n²)</h3>
<pre><code>prefix[0] = 0
for i in 0..n-1: prefix[i+1] = prefix[i] + A[i]
for start in 0..n-1:
    for end in start..n-1:
        consider prefix[end+1] - prefix[start]</code></pre>
<p>Every window is scored exactly once. The prefix makes each score O(1), so the double loop is quadratic rather than cubic. Correctness is the claim that the best pair is the best window. Best, average, and worst time are the same because every pair is visited. Extra space is the prefix, Θ(n).</p>
<h3>Divide and conquer, Θ(n log n)</h3>
<pre><code>if one element: return it when positive, else no trade
mid = (low + high) // 2
return the best of
    DIVIDE(low, mid),
    DIVIDE(mid+1, high),
    best suffix of the left half + best prefix of the right half</code></pre>
<p>Any optimal window is entirely left of mid, entirely right of mid, or it crosses mid. A crossing window is a left suffix plus a right prefix, and both of those are found with a linear scan. The recurrence T(n) = 2T(n/2) + Θ(n) solves to Θ(n log n) in every case. The call stack is Θ(log n).</p>
<h3>Kadane, Θ(n)</h3>
<pre><code>current = 0
for i in 0..n-1:
    if current &lt; 0: restart at i
    current += A[i]
    keep [start, i] when it is the best positive window so far</code></pre>
<p>A negative running sum is thrown away because appending it to a later element cannot help. The optimal window itself never contains a point where the sum from its start is negative, or a suffix of that window would be better. One pass is enough. Best, average, and worst time are Θ(n), and extra space is Θ(1). A linear scan is optimal: an unread element can change the answer.</p>
<h3>Top-K by sorting, and Top-K by a heap</h3>
<pre><code>SORT: order by score descending, name ascending, and keep K
HEAP: min-heap of the K weakest survivors
      push until the heap is full
      replace the minimum when a better record arrives
      sort those K at the end</code></pre>
<p>Sorting is correct because a total order puts the answer in the first K positions. The merge sort is Θ(n log n) in the best, average, and worst case, because every level of the recursion merges all n items. The heap invariant says every rejected record is worse than the current minimum. Its worst case is Θ(n log k), when every arrival enters the heap. Its best case is Θ(n + k log k), when the first K records are already the answer. Extra heap space is Θ(k). The study uses k = {k}.</p>
</section>
<section id="complexity">
<h2>Complexity</h2>
<table>
<thead><tr><th>Algorithm</th><th>Best time</th><th>Average time</th><th>Worst time</th><th>Extra space</th></tr></thead>
<tbody>
<tr><td>Brute-force subarray</td><td>Θ(n²)</td><td>Θ(n²)</td><td>Θ(n²)</td><td>Θ(n)</td></tr>
<tr><td>Divide and conquer</td><td>Θ(n log n)</td><td>Θ(n log n)</td><td>Θ(n log n)</td><td>Θ(log n)</td></tr>
<tr><td>Kadane</td><td>Θ(n)</td><td>Θ(n)</td><td>Θ(n)</td><td>Θ(1)</td></tr>
<tr><td>Top-K sort (merge sort)</td><td>Θ(n log n)</td><td>Θ(n log n)</td><td>Θ(n log n)</td><td>Θ(n)</td></tr>
<tr><td>Top-K heap</td><td>Θ(n + k log k)</td><td>Θ(n log k) bound</td><td>Θ(n log k)</td><td>Θ(k)</td></tr>
</tbody>
</table>
<p class="note">The heap's average bound is a safe upper bound. On random scores with a fixed k, most late records lose one comparison against the root and never enter the heap, so the measured curve can sit close to linear. The worst-case input in the benchmark forces an insertion on every record.</p>
</section>
<section id="results">
<h2>Results</h2>
<p>Each timed cell is the median of {trials} trials on the same records. The second line is the operation count: pair iterations for brute force, element reads for divide and conquer, loop iterations for Kadane, and comparisons for Top-K. Brute force is executed through 10,000 records. Larger brute-force times are the n² projection from that 10,000-record median, in milliseconds, and they are labeled projected. They were not measured. At 10,000 records the brute-force median was about {ratio:.0f} times Kadane's median ({html.escape(fmt_ms(brute_10k["median_ms"]))} versus {html.escape(fmt_ms(kadane_10k["median_ms"]))}). The same constant projects brute force to {html.escape(clock(window_row(results, "brute_force", 100000)))} at 100,000 records and {html.escape(clock(window_row(results, "brute_force", 1000000)))} at 1,000,000 records.</p>
<p>{growth}</p>
<h3>Maximum subarray</h3>
{window_table(results)}
<img class="figure" src="assets/max-subarray-time.png" alt="Log-log plot of maximum-subarray runtime versus number of records">
<img class="figure" src="assets/max-subarray-ops.png" alt="Log-log plot of maximum-subarray operation counts versus number of records">
<p class="note">Solid marks were timed. The dashed brute-force line is the projection. The operation plot has no projection: n(n+1)/2 is exact at every size, and the divide-and-conquer count is from a dry recursion that does not depend on the values.</p>
<h3>Top-{k}, records in market order</h3>
{top_table(results, "random")}
<img class="figure" src="assets/topk-time.png" alt="Log-log plot of sort and heap runtime on market-ordered records">
<h3>Heap best case and worst case</h3>
<p>Best case puts the true top {k} first. Worst case feeds improving scores so every record enters the heap.</p>
<table>
<thead><tr><th>Heap input</th>{"".join(f"<th>{size:,}</th>" for size in results["sizes"])}</tr></thead>
<tbody>
<tr><td>Best case</td>{"".join(f"<td>{html.escape(fmt_ms(top_row(results, 'binary_heap', 'best_for_heap', size)['median_ms']))}<br>comps {fmt_ops(top_row(results, 'binary_heap', 'best_for_heap', size)['operations'])}</td>" for size in results["sizes"])}</tr>
<tr><td>Random</td>{"".join(f"<td>{html.escape(fmt_ms(top_row(results, 'binary_heap', 'random', size)['median_ms']))}<br>comps {fmt_ops(top_row(results, 'binary_heap', 'random', size)['operations'])}</td>" for size in results["sizes"])}</tr>
<tr><td>Worst case</td>{"".join(f"<td>{html.escape(fmt_ms(top_row(results, 'binary_heap', 'worst_for_heap', size)['median_ms']))}<br>comps {fmt_ops(top_row(results, 'binary_heap', 'worst_for_heap', size)['operations'])}</td>" for size in results["sizes"])}</tr>
</tbody>
</table>
<img class="figure" src="assets/heap-cases.png" alt="Bar chart comparing best-case and worst-case heap runtime">
<p>Comparison counts follow the case analysis more cleanly than the clock does. At one million records the best-case heap makes about n comparisons and the worst-case heap makes about 4.4n, because every arrival is inserted. The random-order heap also makes about n comparisons, so it is the easy case in the comparison model. Its wall-clock time is nevertheless the fastest of the three at 100,000 and 1,000,000 records. The best-case and worst-case inputs are permutations produced by sorting Python objects, and scanning those pointers is less local than scanning the array in allocation order. The operation column is the one that confirms best versus worst. The clock column is the one a user would feel, and it should not be described as a pure Θ(n log k) curve on market order.</p>
<p>On the 472-stock product question the three window algorithms agreed, and sort, heap, and quickselect agreed. That check is separate from the scaling study: Apple has 6,573 closes (6,572 changes) in the Kaggle file, and the ranking has 472 stocks. Quickselect is in the tool and the tests. The required Top-K comparison is sort versus heap, so these tables stop there.</p>
</section>
<section id="demo">
<h2>Demo</h2>
<p>From the repository root, with Python 3.12:</p>
<pre><code>python3 -m unittest discover -s tests
python3 -m analyzer tests/fixtures/sample.csv --ticker AAPL --k 3
python3 -m analyzer data/SP500_Historical_Data.csv --ticker AAPL --k 10</code></pre>
<p>The sample fixture is committed, so the tests and the small demo do not need the network. The full run below used the downloaded Kaggle CSV at <code>data/SP500_Historical_Data.csv</code>. <code>--fetch</code> remains an optional Yahoo Finance fallback and does not recreate this file. One run on the Kaggle file printed:</p>
<pre><code>{html.escape(DEMO)}</code></pre>
</section>
<section id="technologies">
<h2>Technologies</h2>
<ul>
<li>Python 3.12. The analyzer, the tests, and the benchmark timer use the standard library.</li>
<li>unittest for the agreement tests and the operation-count checks.</li>
<li>matplotlib for the four figures. It is listed in <code>requirements.txt</code> and is not imported by the trading tool.</li>
<li>GitHub Pages serves this <code>docs/</code> directory.</li>
<li>The downloaded Kaggle CSV <code>SP500_Historical_Data.csv</code> for every reported measurement. Yahoo Finance is only the optional <code>--fetch</code> fallback.</li>
</ul>
</section>
<section id="team">
<h2>Team</h2>
<table>
<thead><tr><th>Name</th><th>What to ask this person about</th></tr></thead>
<tbody>
<tr><td>Aashish Joshi</td><td>Brute force in <code>max_subarray.py</code>: the double loop, the earliest-window tie rule, and why 100K and 1M brute force are projected. Also the data loading, <code>prices.py</code>, and the command-line report.</td></tr>
<tr><td>Aron Dardouri</td><td>Kadane's scan in <code>max_subarray.py</code>: the running-sum reset, the linear bound, and why it is the algorithm to ship. Also <code>top_k.py</code>: the size-K heap, the merge sort, and the best-case versus worst-case heap trials, the pseudocode in <code>algorithms.md</code>, and the slides.</td></tr>
<tr><td>Bhartendra Kumar Mandal</td><td>Divide and conquer in <code>max_subarray.py</code>: the crossing scan, the recurrence, and the earliest-window tie rule. Also <code>benchmark.py</code>: the trial harness and the operation counts, and the paper and site generator <code>render.py</code>.</td></tr>
</tbody>
</table>
<p>Resume lines for each person are in <a href="../CONTRIBUTIONS.md">CONTRIBUTIONS.md</a> in the repository. The presentation script names the speaker on every slide.</p>
</section>
<section id="resources">
<h2>Resources</h2>
<ul>
<li><a href="https://github.com/aashish000000/CPS3440-Stock-Algorithm-Analyzer">GitHub repository</a></li>
<li><a href="{html.escape(SITE)}">This site</a></li>
<li><a href="https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data">Kaggle S&amp;P 500 historical data</a></li>
<li>Cormen, Leiserson, Rivest, and Stein, <em>Introduction to Algorithms</em>, maximum-subarray chapter.</li>
<li>Bentley, <em>Programming Pearls</em>, the one-pass maximum-subarray scan often credited to Kadane.</li>
<li>Cormen, Leiserson, Rivest, and Stein, merge sort and heaps, in <em>Introduction to Algorithms</em>.</li>
<li><a href="https://kean.smartcatalogiq.com/en/2026-2027/undergraduate-catalog/courses/cps-computer-science/3000/cps-3440">CPS 3440 catalog description</a></li>
<li><a href="paper.html">Technical paper</a> and <a href="algorithms.md">full pseudocode and proofs</a></li>
</ul>
</section>
</main>
</body>
</html>
"""


def build_paper(results: dict) -> str:
    k = results["top_k"]["k"]
    trials = results["trials"]
    bf10 = window_row(results, "brute_force", 10000)
    kad10 = window_row(results, "kadane", 10000)
    kad1m = window_row(results, "kadane", 1_000_000)
    dc1m = window_row(results, "divide_and_conquer", 1_000_000)
    ratio_10k = bf10["median_ms"] / kad10["median_ms"]
    heap_1m = top_row(results, "binary_heap", "random", 1_000_000)
    sort_1m = top_row(results, "full_sort", "random", 1_000_000)
    heap_worst_1m = top_row(results, "binary_heap", "worst_for_heap", 1_000_000)
    heap_best_1m = top_row(results, "binary_heap", "best_for_heap", 1_000_000)
    pred = results["max_subarray"]["brute_force_prediction"]["predicted_ms"]
    proj_100k_min = pred["100000"] / 60000
    proj_1m_hours = pred["1000000"] / 3_600_000
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Algorithmic efficiency on S&amp;P 500 history</title>
<style>{PAPER_STYLE}</style>
</head>
<body>
<h1>Finding One Trade and the Top Movers:<br>Maximum Subarray and Top-K on S&amp;P 500 History</h1>
<p class="authors">Aashish Joshi, Aron Dardouri, and Bhartendra Kumar Mandal</p>
<p class="meta">CPS 3440 Analysis of Algorithms, Kean University</p>

<h2>Abstract</h2>
<p>We compare algorithms for two problems on 26 years of real S&amp;P 500 data: the best single buy and later sell (the maximum-subarray problem) and the K largest movers (Top-K). For the first we implement brute force, divide and conquer, and Kadane's scan. For the second we implement a full merge sort, a size-K binary heap, and quickselect. All algorithms agree on every checked input. We time them on prefixes of 1,000 to 1,000,000 records ({trials} trials, median) and also count operations exactly. Measured costs follow the theoretical bounds: brute force took {fmt_ms(bf10["median_ms"])} at 10,000 records against {fmt_ms(kad10["median_ms"])} for Kadane, and at one million records Kadane took {fmt_ms(kad1m["median_ms"])} and divide and conquer {fmt_ms(dc1m["median_ms"])}. A size-{k} heap beat the full sort on ordinary input ({fmt_ms(heap_1m["median_ms"])} against {fmt_ms(sort_1m["median_ms"])}) but not by the same margin on adversarial input. Brute force was not run beyond 10,000 records, and its larger times are an n² projection that we label as such.</p>

<h2>1. Introduction</h2>
<p>A price series is both a finance problem and an algorithms problem. Once daily changes replace prices, the best single buy and later sell is the maximum-subarray problem: find a contiguous block whose sum is at least that of every other block [1, 2]. Ranking records is the selection problem called Top-K. Both have correct algorithms whose asymptotic costs are far apart, which makes them a good test of how well theory predicts practice. The paper asks two questions. <strong>RQ1:</strong> do the three window algorithms agree, and does their running time follow &Theta;(n&sup2;), &Theta;(n log n), and &Theta;(n)? <strong>RQ2:</strong> when does a size-K heap beat a full sort, and what do best-case and worst-case inputs do to that claim? This is an analysis of algorithms, not price prediction.</p>

<h2>2. Problem and dataset</h2>
<p>Let P be adjusted closing prices. The change array is A[i] = P[i+1] &minus; P[i], stored as an integer number of micro-dollars so that every sum is exact. Then A[start] + &hellip; + A[end] = P[end+1] &minus; P[start], so the best trade is the maximum-sum block. Among equal windows we return the earliest start and then the earliest end, and if every window loses money the result is the empty trade (profit 0). All three window algorithms must return the same object. Top-K uses the total order (higher score, then earlier name). The command-line report ranks the 472 stocks by buy-and-hold return; the scaling study instead scores every day-to-day move in the file ({results["source_moves"]:,} records), because 472 items are too few for a scaling plot.</p>
<p><strong>Dataset.</strong> We use the Kaggle file <code>SP500_Historical_Data.csv</code> [9]: 2,703,531 rows, 472 tickers, 3 January 2000 through 20 February 2026, with columns Ticker, Date, Open, High, Low, Close, Adj Close, and Volume. We use only Ticker, Date, and Adj Close. Rows with a blank ticker, date, or price are skipped, and prices are sorted by date within each ticker. The file is not redistributed with the code (about 143 MB); the repository gives download instructions, and its license is that of the Kaggle page.</p>

<h2>3. Algorithms</h2>
<pre>BRUTE(A):  prefix[i+1] = prefix[i] + A[i]
           for start in 0..n-1: for end in start..n-1: consider prefix[end+1] - prefix[start]
DIVIDE(lo, hi): if lo = hi: return A[lo] if positive else no trade
           mid = (lo+hi)/2; return best of DIVIDE(lo,mid), DIVIDE(mid+1,hi), CROSS(lo,mid,hi)
           CROSS = best suffix ending at mid + best prefix starting at mid+1
KADANE(A): current = 0; for i: if current < 0: current = 0, start = i
           current += A[i]; if current > 0: keep better of best and [start, i]
SORT(items, k): merge sort by (-score, name); return first k
HEAP(items, k): min-heap of size k, weakest at the root; push while it has room,
           then replace the root when the next record is better; sort the k survivors
QUICKSELECT(items, k): partition around a median-of-three pivot until the best k are in front</pre>
<p><strong>Correctness.</strong> Brute force considers every nonempty window once, so the best one is optimal. For divide and conquer, an optimal window lies wholly in the left half, wholly in the right half, or crosses the midpoint; a crossing window is a suffix of the left half plus a prefix of the right half, and two linear scans maximize those pieces, so the best of the three candidates is optimal (induction on length). Kadane never needs to extend a negative running sum: if the running sum from an optimal start p were negative at some r inside the window, then [r+1, q] would beat it, a contradiction. The sort realizes the total order. The heap keeps the invariant that every record outside it is worse than its root, so a true top-K record can only be rejected if K better records are already inside, which is impossible [4]. Quickselect is Hoare's Find [3].</p>
<table>
<thead><tr><th>Algorithm</th><th>Best</th><th>Average</th><th>Worst</th><th>Extra space</th></tr></thead>
<tbody>
<tr><td>Brute force</td><td>&Theta;(n&sup2;)</td><td>&Theta;(n&sup2;)</td><td>&Theta;(n&sup2;)</td><td>&Theta;(n)</td></tr>
<tr><td>Divide and conquer</td><td>&Theta;(n log n)</td><td>&Theta;(n log n)</td><td>&Theta;(n log n)</td><td>&Theta;(log n)</td></tr>
<tr><td>Kadane</td><td>&Theta;(n)</td><td>&Theta;(n)</td><td>&Theta;(n)</td><td>&Theta;(1)</td></tr>
<tr><td>Merge sort Top-K</td><td>&Theta;(n log n)</td><td>&Theta;(n log n)</td><td>&Theta;(n log n)</td><td>&Theta;(n)</td></tr>
<tr><td>Heap of size k</td><td>&Theta;(n + k log k)</td><td>&Theta;(n log k) bound</td><td>&Theta;(n log k)</td><td>&Theta;(k)</td></tr>
<tr><td>Quickselect</td><td>&Theta;(n)</td><td>&Theta;(n)</td><td>&Theta;(n&sup2;)</td><td>&Theta;(log n)</td></tr>
</tbody></table>
<p class="caption">Table 1. Time and extra space. The divide-and-conquer recurrence T(n) = 2T(n/2) + &Theta;(n) solves to &Theta;(n log n) by the Master Theorem [1, 5]. Kadane's linear bound is tight, because any correct algorithm must read every entry.</p>

<h2>4. Experimental method</h2>
<p>We time the production functions on prefixes of 1,000, 10,000, 100,000, and 1,000,000 records of the real data, {trials} trials each, and report the median. A second metric counts work exactly: pair iterations, element reads, or comparisons. Brute force is executed only through 10,000 records, where one trial already takes seconds. Its times at 100,000 and 1,000,000 records are c&middot;n&sup2; with c fitted from the 10,000-record median, and the tables and figures label them projected. The Top-K study uses k = {k} on three arrangements of the same records: market order (the file's order), a best case with the true top K first, and a worst case with scores ascending so that every arrival replaces the root. All timings come from one laptop and vary by machine.</p>

<h2>5. Results</h2>
{window_table(results)}
<p class="caption">Table 2. Median time and exact operation count of the window algorithms. Entries marked projected were not timed.</p>
<img src="assets/max-subarray-time.png" alt="Runtime of the three maximum-subarray algorithms">
<p class="caption">Figure 1. Median runtime. The dashed brute-force segment is the n&sup2; projection and was not timed.</p>
<p>At 10,000 changes brute force took {fmt_ms(bf10["median_ms"])} and Kadane {fmt_ms(kad10["median_ms"])}, so the linear scan was about {ratio_10k:.0f} times faster. Brute force would need about {proj_100k_min:.0f} minutes at 100,000 records and {proj_1m_hours:.0f} hours at 1,000,000 by the projection. On the real Apple series (6,573 closes) all three algorithms returned the same window: buy 8 October 2002 at $0.20, sell 2 December 2025 at $285.92, profit $285.72 per share. Sort, heap, and quickselect returned the same top 10 buy-and-hold returns, led by NVDA.</p>
{top_table(results, "random")}
<p class="caption">Table 3. Top-K on market order, k = {k}: median time and comparisons.</p>
<img src="assets/heap-cases.png" alt="Best-case and worst-case heap times">
<p class="caption">Figure 2. Heap wall-clock time on the prepared best-case and worst-case layouts. At one million records the best case does {fmt_ops(heap_best_1m["operations"])} comparisons, market order {fmt_ops(heap_1m["operations"])}, and the worst case {fmt_ops(heap_worst_1m["operations"])}.</p>

<h2>6. Theory versus observed performance</h2>
<p>Where the model is a tight bound that does not depend on the data, the measurements follow it. The log-log slope of brute force from 1,000 to 10,000 records is {slope(results, "brute_force", 1000, 10000)} against the model value 2, and its operation count is exactly n(n+1)/2. Kadane's operation count is exactly n and its wall-clock slope from 1,000 to 1,000,000 records is {slope(results, "kadane", 1000, 1000000)}. Divide-and-conquer reads grow a little faster than linear, as n log n requires (20,951,424 reads at one million records), while its wall-clock slope from 10,000 to 1,000,000 records is {slope(results, "divide_and_conquer", 10000, 1000000)}. Divide and conquer is also about {dc1m["median_ms"] / kad1m["median_ms"]:.1f} times slower than Kadane at one million records, because each Python call allocates a result: two algorithms with efficient bounds can have different constant factors. Peak traced memory matched the space column of Table 1.</p>
<p>The heap is where the data matters, and it has to be read in two columns. On market order a late random record rarely beats the current root, so the heap makes about one comparison per record ({fmt_ops(heap_1m["operations"])}), against {fmt_ops(heap_best_1m["operations"])} when the top K are already first and {fmt_ops(heap_worst_1m["operations"])} when every record is inserted. The merge sort has no such split, because it does &Theta;(n log n) comparisons whatever the order. The clock does not copy the comparison story exactly: the prepared best-case array took {fmt_ms(heap_best_1m["median_ms"])}, slower than market order, because the prepared arrays are permutations of Python objects and lose memory locality. An operation count describes the algorithm, while a clock describes the algorithm and the machine, so we report both.</p>

<h2>7. Algorithmic efficiency versus computational hardness</h2>
<p>Efficiency is a property of an algorithm and hardness is a property of a problem. Brute force for maximum subarray is correct and polynomial, but it is the wrong polynomial. Kadane shows that the problem is in P, so the slow runtime comes from the algorithm and not from the problem. A faster language or a better loop constant would not change that classification, and the dashed line in Figure 1 is a statement about this implementation in this interpreter.</p>
<p>Hardness appears when the question changes shape. Cardinality-constrained mean-variance portfolio selection chooses at most m assets that are optimal for a quadratic objective of expected return and covariance, and it is NP-hard [7, 6]. Top-K maximizes a linear score with no interaction between the chosen names, which is why a heap of size K is enough. Once the score of a set is not the sum of the scores of its members, that argument fails. The right response to a slow algorithm is a better algorithm; the right response to a hard problem is an approximation, a heuristic with a stated gap, or a proof that a polynomial algorithm would collapse P and NP.</p>

<h2>8. Limitations and ethical / societal considerations</h2>
<p><strong>Limitations.</strong> Timings come from one machine and one Python interpreter and vary from run to run, especially the million-record sort. Brute force at 100,000 and 1,000,000 records is a projection, not a measurement. The dataset contains only companies that are in the index today, so it has survivorship bias [8]. It uses adjusted closes only and ignores trading costs and taxes. The "best trade" found with hindsight is not something an investor could have planned, and the Top-K scaling study ranks daily moves, not stocks.</p>
<p><strong>Ethical and societal considerations.</strong> This work is analysis of algorithms, not financial advice and not price prediction. A reader could mistake a hindsight result such as "buy AAPL in 2002" for a strategy, so we state the limitations above wherever the result appears. The data is public, contains no personal information, and is not redistributed with the code. Efficient algorithms also lower the cost of analysis for everyone, but they do not remove the need to question what the data leaves out.</p>

<h2>9. Course learning objective reflections</h2>
<p><strong>A. Efficiency matters.</strong> At 10,000 records brute force took {fmt_ms(bf10["median_ms"])} and Kadane {fmt_ms(kad10["median_ms"])}, about {ratio_10k:.0f} times faster, and the gap grows with n: the projection for brute force at one million records is about {proj_1m_hours:.0f} hours against {fmt_ms(kad1m["median_ms"])} for Kadane.</p>
<p><strong>B. Complexity.</strong> Kadane does one pass with a constant amount of extra memory, so it is &Theta;(n) time and &Theta;(1) space in every case. Measurements agreed: the operation count is exactly n, the slope is {slope(results, "kadane", 1000, 1000000)}, and peak traced memory stayed under 500 bytes.</p>
<p><strong>C. Algorithms.</strong> We built a repertoire of six algorithms and compared them: brute force, divide and conquer, Kadane, merge sort, the size-K heap, and quickselect. The heap wins on ordinary input because k stays small while n grows, but its worst case is much slower than its best case, so the best algorithm depends on the input.</p>
<p><strong>D. Hardness.</strong> Maximum subarray is in P because Kadane is a correct linear algorithm. A nearby market problem, cardinality-constrained portfolio selection, is NP-hard [7], and a faster implementation would not change that.</p>

<h2>10. Conclusion</h2>
<p>On the real S&amp;P 500 file the three window algorithms agree and the three Top-K algorithms agree. Measured running times follow the theoretical bounds when the bound is tight and independent of the data, and they show the finer best-case and worst-case behavior for the heap. We recommend Kadane for the best single trade and a size-K heap for Top-K on ordinary data. Brute force at one million records is a labelled projection, and the exact pair count n(n+1)/2 stands in for the trial we did not run. The code, tests, benchmark data, and figures are in the project repository.</p>

<h2>11. Individual contributions</h2>
<p><strong>Aashish Joshi:</strong> the brute-force algorithm, the price-loading code (<code>prices.py</code>), the command-line tool, the README, and the research notebook. <strong>Bhartendra Kumar Mandal:</strong> the divide-and-conquer algorithm, the benchmark runner and figures, and the website generator. <strong>Aron Dardouri:</strong> Kadane's algorithm, the Top-K code (merge sort, heap, quickselect), and the pseudocode and correctness notes. Details and resume bullets are in <code>CONTRIBUTIONS.md</code>.</p>

<h2>References</h2>
<p>[1] Cormen, T. H., Leiserson, C. E., Rivest, R. L., &amp; Stein, C. (2022). <em>Introduction to Algorithms</em> (4th ed.). MIT Press.</p>
<p>[2] Bentley, J. (1984). Programming pearls: Algorithm design techniques. <em>Communications of the ACM, 27</em>(9), 865&ndash;873. https://doi.org/10.1145/358234.381162</p>
<p>[3] Hoare, C. A. R. (1961). Algorithm 65: Find. <em>Communications of the ACM, 4</em>(7), 321&ndash;322. https://doi.org/10.1145/366622.366647</p>
<p>[4] Williams, J. W. J. (1964). Algorithm 232: Heapsort. <em>Communications of the ACM, 7</em>(6), 347&ndash;348. https://doi.org/10.1145/512274.3734138</p>
<p>[5] Bentley, J. L., Haken, D., &amp; Saxe, J. B. (1980). A general method for solving divide-and-conquer recurrences. <em>ACM SIGACT News, 12</em>(3), 36&ndash;44. https://doi.org/10.1145/1008861.1008865</p>
<p>[6] Garey, M. R., &amp; Johnson, D. S. (1979). <em>Computers and Intractability: A Guide to the Theory of NP-Completeness</em>. W. H. Freeman.</p>
<p>[7] Bienstock, D. (1996). Computational study of a family of mixed-integer quadratic programming problems. <em>Mathematical Programming, 74</em>(2), 121&ndash;140. https://doi.org/10.1007/BF02592208</p>
<p>[8] Elton, E. J., Gruber, M. J., &amp; Blake, C. R. (1996). Survivor bias and mutual fund performance. <em>The Review of Financial Studies, 9</em>(4), 1097&ndash;1120. https://doi.org/10.1093/rfs/9.4.1097</p>
<p>[9] Saleeby, J. S&amp;P 500 historical data (OHLC) [Data set]. Kaggle. https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data</p>
</body>
</html>
"""


def write_qr() -> Path:
    import qrcode

    destination = DOCS / "assets" / "site-qr.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
    code.add_data(SITE)
    code.make(fit=True)
    image = code.make_image(fill_color="#14342b", back_color="white")
    image.save(destination)
    return destination


def main() -> None:
    results = load()
    DOCS.mkdir(parents=True, exist_ok=True)
    qr_path = write_qr()
    (DOCS / "index.html").write_text(build_site(results), encoding="utf-8")
    (DOCS / "paper.html").write_text(build_paper(results), encoding="utf-8")
    print(f"wrote {DOCS / 'index.html'}")
    print(f"wrote {DOCS / 'paper.html'}")
    print(f"wrote {qr_path}")


if __name__ == "__main__":
    main()
