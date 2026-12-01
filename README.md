# Historical Stock Market Algorithm Analyzer

CPS 3440 group project at Kean University. The program finds the best single buy and later sell in a price series, and the top movers in a universe, with several algorithms whose costs are far apart. Every published timing was run on the downloaded Kaggle S&P 500 file.

Team: Aashish Joshi, Aron Dardouri, and Bhartendra Kumar Mandal. See `CONTRIBUTIONS.md` for who wrote what.

Site: https://aashish000000.github.io/CPS3440-Stock-Algorithm-Analyzer/

Technical paper: [HTML](https://aashish000000.github.io/CPS3440-Stock-Algorithm-Analyzer/paper.html) · [PDF](docs/paper.pdf) · Presentation: [slides (.pptx)](presentation/CPS3440-Stock-Algorithm-Analyzer.pptx) · [speaker script](presentation/SPEAKER_SCRIPT.md)

Notebook: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aashish000000/CPS3440-Stock-Algorithm-Analyzer/blob/main/notebooks/Stock_Algorithm_Analyzer.ipynb)

![Maximum-subarray running time on the S&P 500 data (log-log): brute force, divide and conquer, and Kadane](docs/assets/max-subarray-time.png)

## Problem

Given 26 years of daily S&P 500 prices, answer two questions:

1. **Best single trade:** for one stock, which buy day and later sell day give the largest profit per share? With daily price changes, this is the maximum-subarray problem.
2. **Top movers:** across all tickers, which K stocks had the largest returns? This is Top-K selection.

Each question is solved by several algorithms with very different costs, and the project measures whether the observed running times follow the theory.

## Major results

| Algorithm | 10,000 records | 1,000,000 records |
| --- | --- | --- |
| Brute force, Θ(n²) | 12.74 s (measured) | about 35.4 hours (projected, not run) |
| Divide and conquer, Θ(n log n) | 10.6 ms | 1.28 s |
| Kadane, Θ(n) | 2.91 ms | 311 ms |
| Top-K full merge sort, Θ(n log n) | 19.7 ms | 4.26 s (18,638,382 comparisons) |
| Top-K size-10 heap, Θ(n log k) | 1.61 ms | 156 ms (1,000,400 comparisons) |

- Brute force is about 4,400 times slower than Kadane at 10,000 records, and its log-log slope (2.50) is close to the predicted 2.
- Kadane's slope is 1.01 and divide and conquer's wall-clock slope is 1.04; the exact element-read count for divide and conquer follows n log n.
- The heap does about 18 times fewer comparisons than the full sort at one million records, as Θ(n log k) versus Θ(n log n) predicts.
- All three window algorithms return the same AAPL trade, and all three Top-K algorithms return the same top 10.

## Technologies

Python 3.12 (standard library for every algorithm), `unittest` for tests, matplotlib for charts, python-pptx for the slides, qrcode and Pillow for the site QR code, Google Colab for the research notebook, and GitHub Pages for the website.

## Layout

| Path | What it is |
| --- | --- |
| `analyzer/` | The library and the command-line tool. Standard library only. |
| `notebooks/` | Research notebook that runs the whole study. Opens in Google Colab. |
| `LICENSE` | MIT license. |
| `results/`, `figures/` | Output folders for regenerated benchmark JSON and charts (see their README files). |
| `benchmarks/results.json` | Five-trial medians, operation counts, and the brute-force projection. |
| `docs/` | GitHub Pages: the site, the paper, the PDF, and the figures. |
| `docs/algorithms.md` | Pseudocode, correctness, and best, average, and worst bounds. |
| `presentation/` | The slide deck and the timed speaker script. |
| `tests/` | Unit tests, including the CLRS maximum-subarray example. |
| `CONTRIBUTIONS.md` | Responsibilities and two resume bullets per person. |
| `data/` | Dataset instructions in `data/README.md`. The CSV itself is gitignored (about 143 MB). |

## Algorithms

Daily adjusted-close changes are integers in micro-dollars. The sum of a contiguous block is the profit per share of one buy and one later sell. Ties keep the earliest window.

| Algorithm | Best | Average | Worst | Extra space |
| --- | --- | --- | --- | --- |
| Brute force | Θ(n²) | Θ(n²) | Θ(n²) | Θ(n) |
| Divide and conquer | Θ(n log n) | Θ(n log n) | Θ(n log n) | Θ(log n) |
| Kadane | Θ(n) | Θ(n) | Θ(n) | Θ(1) |

Top-K uses the order (higher score, then earlier ticker). The scaling study uses k = 10.

| Algorithm | Best | Average | Worst | Extra space |
| --- | --- | --- | --- | --- |
| Full sort (own merge sort) | Θ(n log n) | Θ(n log n) | Θ(n log n) | Θ(n) |
| Binary heap of size K | Θ(n + k log k) | Θ(n log k) bound | Θ(n log k) | Θ(k) |
| Quickselect | Θ(n) | Θ(n) | Θ(n²) | Θ(log n) |

The merge sort and the binary heap are written in `analyzer/top_k.py` (no `sorted()` or `heapq` inside the algorithms). Python's `sorted()` and `heapq` appear only in the tests, as independent checkers. Quickselect is in the tool and the tests. The benchmark tables compare the sort with the heap.

## Requirements

The analyzer and the tests need Python 3.12 and the standard library.

```bash
python3 -m pip install -r requirements.txt
```

`requirements.txt` covers matplotlib (the figures), qrcode and pillow (the site QR code), and python-pptx (the slides).

## Run the analyzer

Place the Kaggle export at `data/SP500_Historical_Data.csv`. The original dataset is [jacksaleeby/s-and-p500-historical-data](https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data). Columns are `Ticker`, `Date`, `Open`, `High`, `Low`, `Close`, `Adj Close`, and `Volume`. This download has 2,703,531 rows, 472 tickers, and dates from 2000-01-03 through 2026-02-20.

```bash
python3 -m analyzer --ticker AAPL --k 10
python3 -m analyzer --ticker AAPL --k 10 --html docs/results.html
```

On that file the three window algorithms agree: buy AAPL on 2002-10-08 at $0.20 and sell on 2025-12-02 at $285.92, profit $285.72 per share. Sort, heap, and quickselect agree on the top 10 buy-and-hold returns, led by NVDA at 210,811.11%.

`--since` and `--until` take `YYYY-MM-DD`. `--fetch PATH` downloads a Yahoo Finance history and was not used for the paper or the benchmark. The offline sample is `tests/fixtures/sample.csv`.

## Testing

```bash
python3 -m unittest discover -s tests
```

The 22 tests cover the CLRS maximum-subarray example, empty and all-negative inputs, tie-breaking, agreement of brute force, divide and conquer, and Kadane on random inputs, the project's own merge sort and binary heap checked against Python's `sorted()` and `heapq`, Top-K edge cases (k = 0, k larger than the list, ties), loading the sample CSV and the command-line tool, and the benchmark's operation counts.

## Benchmark

```bash
python3 -m analyzer.benchmark --data data/SP500_Historical_Data.csv --out benchmarks/results.json --figures docs/assets
python3 docs/render.py
```

The timer uses prefixes of 1,000, 10,000, 100,000, and 1,000,000 records, five trials, and the median. A second column counts pair iterations, element reads, or comparisons.

Brute force is executed only through 10,000 records (median 12.74 s). The 100,000-record and 1,000,000-record brute-force times are the n² projection from that median: 21.2 minutes and 35.4 hours. They are labeled projected. They were not measured. Kadane's measured median at 1,000,000 records is 311 ms. Divide and conquer's is 1.28 s. On market order at 1,000,000 daily moves, the size-10 heap median is 156 ms and the full sort median is 4.26 s. Timings vary by machine, so re-run the benchmark before quoting them.

`docs/render.py` rebuilds `docs/index.html` and `docs/paper.html` from `benchmarks/results.json`, and writes `docs/assets/site-qr.png`.

## Paper, slides, and site

GitHub Pages serves the `docs/` directory. The technical paper is `docs/paper.html` and `docs/paper.pdf` (10 pages). It includes the section **Algorithmic Efficiency versus Computational Hardness**, a theory-versus-observed discussion, and CLO reflections A through D.

Regenerate the PDF from the repository root:

```bash
google-chrome --headless --disable-gpu --no-sandbox \
  --user-data-dir=/tmp/chrome-paper \
  --no-pdf-header-footer \
  --print-to-pdf=docs/paper.pdf \
  file://$PWD/docs/paper.html
```

The deck is `presentation/CPS3440-Stock-Algorithm-Analyzer.pptx`. Rebuild it with `python3 presentation/build_slides.py`. The timed script is `presentation/SPEAKER_SCRIPT.md` (about 11 minutes at 150 words per minute). One slide carries the QR code for the site.

## Contributors

| Member | Role |
| --- | --- |
| Aashish Joshi | Brute-force baseline, data loading and command-line tool, README and repository layout, Colab notebook |
| Bhartendra Kumar Mandal | Divide and conquer, benchmark runner and figures, technical paper, site generator |
| Aron Dardouri | Kadane's algorithm, Top-K (merge sort, binary heap, quickselect), pseudocode notes, slides and speaker script |

Details and two resume bullets per member are in `CONTRIBUTIONS.md`.
