# Server Log Analytics

A Python log-processing pipeline that streams server logs lazily, tolerates malformed lines, aggregates error trends using `itertools` and `collections`, and benchmarks comprehension vs. explicit-loop memory behavior on 100,000 lines.

## Tasks Implemented
1. **Lazy Generator Parsing (`log_analytics.py`):** `parse_log_stream()` yields `LogRecord` objects line-by-line while catching malformed records (`ValueError` / wrong column count) without halting ingestion.
2. **Error Trends & Top-N Slicing (`log_analytics.py`):** Uses `itertools.chain` to unify `ERROR` and `CRITICAL` streams, `itertools.groupby` (after chronological sorting) to count errors per hour, and `itertools.islice` to extract the first 10 errors.
3. **Service Grouping & Latency Averages (`log_analytics.py`):** Uses `defaultdict(list)` to group error records by service and a dictionary comprehension to compute average response time per service.
4. **Maximum Latency Comparison (`log_analytics.py`):** Computes peak response time with `functools.reduce` and verifies equivalence against built-in `max()`.
5. **100,000-Line Benchmark (`benchmark_comparison.py` & `comparison_note.md`):** Compares readability, runtime, and peak memory (`tracemalloc`) across list comprehensions, generator expressions, and explicit `for` loops.

## Files Included
* `log_analytics.py` — Main streaming parser, `itertools` error trend analyzer, service aggregator, and `reduce` vs. `max` check.
* `benchmark_comparison.py` — 100,000-line memory and speed benchmark comparing comprehensions and explicit loops.
* `sample_server.log` — 250-line sample server log containing `INFO`, `WARN`, `ERROR`, `CRITICAL`, and injected malformed lines.
* `comparison_note.md` — Short comparison note covering readability, memory footprint, and `reduce` vs. `max`.
* `README.md` — Project overview and usage instructions.

## Running
Requires Python 3.10+ (standard library only).

```bash
# Run log analytics on sample_server.log
python3 log_analytics.py

# Run 100,000-line memory and readability benchmark
python3 benchmark_comparison.py
```
