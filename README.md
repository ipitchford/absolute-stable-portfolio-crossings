# When does balancing a portfolio of absolute stable risks make it larger?

*A disproof near index one, and the regions where the order holds*

Version 0.1.0-candidate, 1 December 2026. DOI [10.5281/zenodo.24729341](https://doi.org/10.5281/zenodo.24729341)
(all versions: [10.5281/zenodo.24729340](https://doi.org/10.5281/zenodo.24729340)). Author: Anonymous.
Release page: https://evidencepress.org/releases/absolute-stable-portfolio-crossings/

**Status: unrefereed research candidate.** The results are written proofs, supported by deterministic interval
certificates at two concrete indices. They were checked by internal AI-assisted review, a proof audit and replays
only; see [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md). This is not peer review, independent reproduction or formal
verification.

## What this is about

Insurers and risk managers often split a fixed exposure across several independent risks. For ordinary risks,
spreading the exposure evenly makes the total less risky. For risks so heavy-tailed that their average loss is
infinite (some catastrophe, operational and cyber losses are modelled this way), spreading can make the total loss
*stochastically larger*: the balanced portfolio is more likely to exceed any given loss level. This "diversification
paradox" is proved for several families, including positive stable and infinite-mean Pareto losses.

**The question.** Chen, Hu, Shneer and Zou (Journal of Applied Probability, 2026) conjectured that the paradox also
holds for the *sizes* (absolute values) of standard stable shocks with index α ≤ 1: shocks from a standard
heavy-tailed family that can be positive or negative. Their simulations at α = 0.1 and α = 0.9 supported it.

**What is new.**
1. *The conjecture is false near index one* (Theorem 2.1, Corollary 2.2). For any lopsided shocks (skewness strictly
   between 0 and full) and any two different allocations, one more balanced than the other, the two loss distributions
   cross at least twice once α < 1 is close enough to one, so neither portfolio is larger. The cause is a single large
   negative shock that the absolute value "folds back" into a moderate loss.
2. *Crossings are unbounded* (Proposition 2.4): with 2J risks, at least 2J crossings can be forced.
3. *Certified examples* (Section 6, Table 2): exact computer-checked interval bounds prove a crossing at α = 0.99,
   skewness 0.3, with the allocations (2,3) and (1,4) that Chen et al. simulated, and at α = 0.98, skewness 0.6, with
   (1/2,1/2) against (1/4,3/4). Two programs with different enclosure methods agree.
4. *Where the paradox does hold* (Theorem 2.5, Corollary 2.6, Figure 1): for symmetric shocks at every index below
   one; whenever the skewness angle is at most π/6 (30 degrees); for every skewness when the index is at most α\*,
   where 0.688 < α\* < 3/4 (a criterion of Simon); and for one-sided shocks. The phase picture
   [figures/phase-picture.png](figures/phase-picture.png) shows where the conjecture is proved true and where it fails.

**Idea of the proof.** Near index one each shock sits near a large typical value m. The tail probabilities of the
portfolio are decided by at most one huge jump, and they can be computed exactly as simple rational functions of the
weights. Concavity of these functions decides which allocation wins in each tail, and the two tails go opposite ways.
The positive results use a representation of a stable law as a positive stable variable times a shifted Cauchy
variable (Devroye and James), plus a Brownian-motion argument.

**Limits.** The failure appears only very close to index one, and the probability differences are tiny: the certified
gaps are at least 0.00025 and 0.00009 (about 0.025 and 0.009 percentage points). Chen et al.'s simulations at α = 0.9
are consistent with this. Floating-point scans (not certified) first see a reversal between α = 0.985 and 0.99 for
Chen et al.'s allocations. The index-one case with skewness, the exact boundary between the true and false regions,
and the exact value of α\* remain open.

**Credit.** Chen, Hu, Shneer and Zou posed the conjecture, gave the inverted-concavity criterion and ran the
simulations; Simon proved the positive-stable threshold; Devroye and James gave the product representation; Ibragimov
earlier showed a reversal of the diversification rule for value at risk of symmetric stable portfolios.

## Contents

| Path | What it is | Licence |
|---|---|---|
| manuscript.pdf, manuscript.tex | The paper (12 pages); start with Section 1 | CC0-1.0 |
| figures/ | Phase picture and certified crossing intervals (PDF and PNG) | CC0-1.0 |
| certificate.md | Derivation and rounding conventions of the certificates; reported enclosures | CC0-1.0 |
| code/finite_witness.py | Certified CDF enclosures (angular-endpoint method, 45-digit mpmath intervals) | MIT |
| code/mpfi_check.cpp | Independent certified enclosures (whole-cell method, 160-bit MPFI) | MIT |
| code/check_crossing_blocks.py | Exact rational arithmetic for the limit sums, margins and the 2J-crossing blocks | MIT |
| code/crossing_figure.py, code/phase_figure.py | Figures and results/crossing-grid.tsv | MIT |
| code/onset_scan.py | Floating-point onset scans and convergence table (not certified) | MIT |
| results/ | Outputs and logs of the programs | CC0-1.0 |
| AI_INDEX.md | Machine-oriented map of claims, evidence and limits | CC0-1.0 |
| REVIEW_SUMMARY.md, PRIOR_ART.md, RESEARCH_GATES.json | Internal review summary, prior-art and limitation records | CC0-1.0 |
| REPLAY_RECEIPT.md, ENVIRONMENT.txt | Release replay and comparison policy | CC0-1.0 |
| ci/compare_results.py, .github/workflows/replay.yml | CI replay and output comparison | MIT |
| refs.bib, CITATION.cff, .zenodo.json, LICENSE.md, MANIFEST.sha256 | Bibliography, citation, licences, hashes | CC0-1.0 |

## Replay

Run from the package root (Python 3.12; packages in requirements.txt; a C++17 compiler with MPFI, MPFR and GMP).
Times are on one CPU.

    python3 -I -O code/finite_witness.py --case chen --output results/witness-chen.json   # ~5 s
    python3 -I -O code/finite_witness.py --case low --output results/witness-low.json     # ~10 s
    python3 -I -O code/check_crossing_blocks.py --output results/blocks.json
    c++ -O2 -std=c++17 code/mpfi_check.cpp -lmpfi -lmpfr -lgmp -o mpfi_check   # macOS/Homebrew: add -I/opt/homebrew/include -L/opt/homebrew/lib
    ./mpfi_check chen && ./mpfi_check low                                        # ~2 s and ~4 s
    python3 -E -s code/crossing_figure.py    # imports finite_witness from code/, hence not -I
    python3 -E -s code/phase_figure.py
    python3 -I code/onset_scan.py --output results/onset_scan.json   # optional, 20-40 min, floating point, not certified

Expected: the certificate programs exit 0 and print "Certified: ...", "Full-cell MPFI enclosures verified both
inequalities." and "ALL CHECKS PASSED"; the enclosures equal those in results/ exactly (integer arithmetic). Every
check exits nonzero on failure and stays active under `python -O`. Negative control: changing the low-case lower
threshold from 59/4 to 16 in finite_witness.py makes it exit 1, as it must.

**Comparison policy across machines** (ENVIRONMENT.txt, ci/compare_results.py): interpreter, platform and
package-version fields are never compared. Certified outputs (witness-*.json/log, blocks.json/log, mpfi-*.log,
crossing-grid.tsv) must match exactly. results/phase_figure.log (a floating-point root) must agree to 1e-9. Figure
bytes are not compared. onset_scan.json is floating-point quadrature and is not rerun in CI: its values are reported
to 3-4 significant figures, CDF values carry quadrature error of about 1e-6, the reversal flag uses a 1e-5 margin, and
the borderline row (α = 0.97, β = 0.9, largest difference −8.2e-6) may change sign under a different maths library,
which is why the paper calls it borderline.

## Citation

Anonymous (2026). *When does balancing a portfolio of absolute stable risks make it larger? A disproof near index
one, and the regions where the order holds.* Version 0.1.0-candidate. Zenodo. https://doi.org/10.5281/zenodo.24729341

Text, figures and data: CC0-1.0. Code: MIT. See LICENSE.md.
