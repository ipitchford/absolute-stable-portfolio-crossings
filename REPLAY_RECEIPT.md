# Replay receipt (v0.1.0-candidate)

Release replay, 1 December 2026, macOS arm64, fresh copy of the approved candidate, cwd = package root, commands as in
README.md. Interpreter recorded inside the run: CPython 3.12.11, NumPy 2.3.5, mpmath 1.3.0 (see ENVIRONMENT.txt).

| Run | Exit | Output vs shipped |
|---|---|---|
| finite_witness.py --case chen (-I -B -O) | 0 | witness-chen.json and log byte-identical; "Certified: ..." |
| finite_witness.py --case low (-I -B -O) | 0 | witness-low.json and log byte-identical; "Certified: ..." |
| check_crossing_blocks.py (-I -B -O) | 0 | blocks.json and log byte-identical; "ALL CHECKS PASSED" |
| mpfi_check chen / low (clang -O2, MPFI) | 0 / 0 | mpfi-chen.log, mpfi-low.log byte-identical |
| crossing_figure.py (-E -s -B) | 0 | crossing-grid.tsv byte-identical; PNG byte-identical; PDF differs in embedded bytes only |
| phase_figure.py (-E -s -B) | 0 | phase_figure.log byte-identical; PNG byte-identical; PDF differs in embedded bytes only |

The shipped figures are the approved ones. onset_scan.py (20-40 minutes, floating point, not certified) was not rerun
for the release; its output is the lead's run of 25 November 2026.

Negative control: finite_witness.py with the low-case lower threshold changed from 59/4 to 16, under python -O:
exit 1, "CHECK FAILED: strict reversal at t=16" (expected, since the difference is negative there).

Comparison policy for other platforms (ENVIRONMENT.txt, ci/compare_results.py): interpreter and environment fields
excluded; certified outputs exact; phase_figure.log to 1e-9; figures not compared.

After the replay only the DOI line on the title page of manuscript.tex was added, the PDF was rebuilt (pdflatex) and
release records were written. Code, results and figures are byte-identical to the replayed candidate. GitHub CI
(Linux) reruns the certified checks, the comparison and the negative control on every push.
