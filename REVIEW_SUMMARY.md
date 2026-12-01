# Review summary (internal, AI-assisted)

This is a public summary of the internal checking of version 0.1.0-candidate, without scores. It is not peer review,
independent reproduction or formal verification. No human referee has assessed the paper.

## What was done (25 November - 1 December 2026)

1. **A Claude review panel in five roles, run as one combined pass** (editor, methodology and rigour, domain,
   perspective, devil's advocate). No correctness problem was found. The panel re-derived by hand the Lévy set-up,
   the bracketing and one-large-jump argument behind both tail limits, the concavity and majorisation step, the
   2J-crossing blocks, the inverted-concavity argument (shifted Cauchy density, Brownian wedge, subordination
   identity, the limit π/6), and checked the product identity against Devroye and James. It recomputed the limit
   gaps independently by Fourier quadrature and replayed the exact checks. Main requests: state the positive results
   (where the order holds) as prominently as the disproof; credit Ibragimov for the earlier symmetric-portfolio
   reversal; describe the narrow numerical window honestly; give a context-first introduction.
2. **One revision round with extensions**: a phase-picture corollary and figure (Corollary 2.6, Figure 1); credit to
   Ibragimov, with the single-risk comparison presented as elementary (Proposition 2.3); a fuller bracketing step in
   the proof of Theorem 2.1 and a remark on slow convergence (Remark 3.1, Table 1); a second certified crossing at
   α = 0.98, skewness 0.6, by both programs; floating-point onset scans labelled as not certified (Table 3); the
   Simon bound sharpened to 0.688 < α\* < 3/4; scripts rewritten so that every check exits nonzero and stays active
   under `python -O`.
3. **A re-review and a line-by-line proof audit of the new and rewritten material**: accept after minor revision; no
   correctness error. Two wording points (an affine rather than scaling identification with Zolotarev's parameter, and
   a sentence that claimed more than the corollary proves about Chen et al.'s question) were corrected; neither
   changes a result. All sixteen certified enclosures were replayed and matched the paper exactly.
4. **Claim-to-output binding**: every number in the text was matched to a program output, an exact hand computation
   or a cited source.
5. **Clean replays** of the certificate programs by the lead and the publisher, byte-identical, and a negative control.

## Objections and how they were handled

| Objection | Disposition |
|---|---|
| The paper reports only the failure; where does the order hold? | Corollary 2.6 and Figure 1: symmetric shocks, angle at most π/6, every skewness for α ≤ α\*, one-sided shocks |
| The single-risk comparison is close to Ibragimov's earlier result | Credited; presented as an elementary observation in the spirit of Ibragimov (Proposition 2.3) |
| The failure window is narrow and might be invisible | Stated plainly: the gaps are small (at least 0.00025 and 0.00009) and scans see no reversal at α = 0.9, consistent with Chen et al.'s simulations |
| The bracketing step and order of limits were compressed | Written out in Section 3 (inequality (3.1), centring, decomposition by number of large jumps) |
| Convergence to the limits is slow | Remark 3.1 and Table 1 (floating point, not certified) |
| The result depends on the location-zero parametrisation; index one is not covered | Section 7 states both; the index-one skewed case is open |
| The panel's numerical value of α\* | Not used: not certified; only Simon's bounds are claimed |

## What was not done

No external or human review; no independent reproduction by an unaffiliated party; no proof-assistant formalisation;
no audit of the internals of mpmath or MPFI; no second-model (Astra/Codex) adversarial review in this batch. The
journal version of Ibragimov (2009) is closed access; the 2005 working-paper version was read and the paper cites only
what that version states. onset_scan.py is floating-point quadrature and is not part of any proof.
