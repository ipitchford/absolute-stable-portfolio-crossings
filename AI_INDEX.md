# AI index: When does balancing a portfolio of absolute stable risks make it larger? (v0.1.0-candidate)

Machine-oriented map of claims, evidence and limits. Human readers should start with [README.md](README.md) ("What
this is about") and the paper [manuscript.pdf](manuscript.pdf) (source [manuscript.tex](manuscript.tex); Section 1
states the question, why it matters, what was known, what is new and a roadmap; Section 7 the scope and open
questions; the unnumbered AI-use statement precedes the references).
DOI 10.5281/zenodo.24729341 (concept 10.5281/zenodo.24729340).
Status: unrefereed candidate; internal AI-assisted review, a proof audit and computation only.

## Notation

X_i independent standard stable S_α(1, β, 0), 0 < α < 1, characteristic function exp{−|t|^α[1 − iβ sgn(t) tan(πα/2)]}
(location-zero convention; the results depend on it); s = |β|; m = s tan(πα/2); weights w ≥ 0 summing to one;
T_w = Σ w_i |X_i|, F_w its distribution function; a ≺ b majorisation (a more balanced), a ≺_* b also not a
permutation; (SD) the conjectured order a ≺ b ⇒ F_a ≤ F_b; inverted concavity: x ↦ P(V > 1/x) concave; skewness angle
φ with s = tan(αφ)/tan(πα/2); α\* Simon's threshold for positive stable laws.

## Claims and where they are proved

| ID | Claim | Location | Status / dependence |
|---|---|---|---|
| LIM | For 0 < s < 1 and strictly positive w, as α ↑ 1: π m^α P{T_w ≤ m(1−u)} → (1−s) Σ_{w_i>u} (w_i/u − w_i/(2w_i−u)) and π m^α P{T_w > m(1+u)} → (1+s)/u + (1−s) Σ w_i/(2w_i+u) | Theorem 2.1, Section 3 | written proof (one large jump) |
| CROSS | For a ≺_* b strictly positive, 0 < s < 1, 0 < u < min(a_i, b_i): for α close to one F_a − F_b has signs −, +, − at three increasing points, so (SD) fails and neither portfolio dominates | Corollary 2.2, Section 4 | written proof |
| EX-MARGIN | For a = (1/2,1/2), b = (1/4,3/4), u = 1/5: lower sums 15/4 and 140/39, upper sums 5/6 and 95/119, limiting margins 25/156 and 25/714 | Section 2 | exact rationals (check_crossing_blocks.py) |
| SINGLE | |X_1| ≤_st |Σ w_i X_i| ≤ Σ w_i|X_i| for every α < 1 and |β| ≤ 1; (SD) holds when |β| = 1 | Proposition 2.3 | elementary; in the spirit of Ibragimov; |β| = 1 is Chen et al. Theorem 5(ii) after folding |
| MANY | With 2J risks, F_a − F_b changes sign at least 2J times for α close to one | Proposition 2.4 | written proof; block identities checked exactly for J ≤ 12 (check_crossing_blocks.py) |
| IC | |X_{α,φ}| is inverted concave exactly for φ ≤ Φ(α) with Φ(α) ∈ [π/6, π/2], nonincreasing in α, Φ(α) → π/6 as α ↑ 1; s_IC(α) ~ π(1−α)/(2√3) | Theorem 2.5, Section 5 | written proof (Devroye-James product representation, Brownian-motion argument) |
| PHASE | (SD) holds for |β| ≤ tan(πα/6)/tan(πα/2) (incl. β = 0, all α < 1); for every β when α ≤ α\*, 0.6884 < α\* < 3/4; for |β| = 1; fails near α = 1 for each 0 < |β| < 1 | Corollary 2.6, Figure 1 | written proof; α\* bounds from Simon (root 0.6884835047 of α = sin²(πα), results/phase_figure.log) |
| CERT | Certified crossings: α = 0.99, β = 0.3, a = (3/5,2/5), b = (4/5,1/5), thresholds 15.5 and 21; α = 0.98, β = 0.6, a = (1/2,1/2), b = (1/4,3/4), thresholds 14.75 and 19; lower-threshold gaps at least 0.0002516 and 0.0000948 | Section 6, Table 2, Figure 2, certificate.md | deterministic interval enclosures by two programs (finite_witness.py, mpfi_check.cpp); integer outputs |
| ONSET | Scans see no reversal for Chen et al.'s allocations at β = 0.3 up to α = 0.985 and see one at 0.99; first reversal between 0.97 and 0.98 for β = 0.6 and 0.9 | Section 6, Table 3; Remark 3.1, Table 1 | floating-point quadrature (onset_scan.py); not certified; α = 0.97, β = 0.9 borderline |

## Evidence

- [code/finite_witness.py](code/finite_witness.py) → [results/witness-chen.json](results/witness-chen.json), [results/witness-low.json](results/witness-low.json) and logs: angular-endpoint enclosures (45-digit mpmath intervals); exits nonzero on failure, also under -O.
- [code/mpfi_check.cpp](code/mpfi_check.cpp) → [results/mpfi-chen.log](results/mpfi-chen.log), [results/mpfi-low.log](results/mpfi-low.log): whole-cell 160-bit MPFI enclosures at twice the angular resolution.
- [code/check_crossing_blocks.py](code/check_crossing_blocks.py) → [results/blocks.json](results/blocks.json): exact rational sums, margins and 2J-crossing blocks.
- [code/crossing_figure.py](code/crossing_figure.py) → [results/crossing-grid.tsv](results/crossing-grid.tsv) and Figure 2; [code/phase_figure.py](code/phase_figure.py) → Figure 1 and [results/phase_figure.log](results/phase_figure.log).
- [code/onset_scan.py](code/onset_scan.py) → [results/onset_scan.json](results/onset_scan.json): floating-point diagnostics, not a proof.
- [certificate.md](certificate.md): derivation, rounding conventions and enclosure table.
- [ci/compare_results.py](ci/compare_results.py): output comparison (environment fields excluded).
- [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md), [ENVIRONMENT.txt](ENVIRONMENT.txt): release replay and comparison policy; [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md): internal review; [RESEARCH_GATES.json](RESEARCH_GATES.json), [PRIOR_ART.md](PRIOR_ART.md): prior-art and limitation records; [refs.bib](refs.bib): bibliography.

## Limits

- The failure is proved only for α in an unspecified left neighbourhood of one; the certified examples are at 0.99 and 0.98, and the gaps are small.
- The case α = 1 with β ≠ 0, the exact boundary between the true and false regions, and the exact value of α\* are open.
- Results use the location-zero convention S_α(1, β, 0); folding a centred variable is a different question.
- Literature search of limited scope. No human referee, independent reproduction or proof-assistant formalisation.

## Replay and records

Commands in [README.md](README.md). CI: [.github/workflows/replay.yml](.github/workflows/replay.yml). Hashes: [MANIFEST.sha256](MANIFEST.sha256). Licences: [LICENSE.md](LICENSE.md); citation: [CITATION.cff](CITATION.cff).
