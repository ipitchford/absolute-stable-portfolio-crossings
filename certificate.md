# Finite certificates for folded stable portfolios

The enclosures below bound genuinely finite probabilities. The input is the signed standard stable law S_alpha(1, beta, 0) (characteristic function exp(-|t|^alpha (1 - i beta sgn(t) tan(pi alpha/2)))), followed by the absolute value. Two cases are certified:

| case | alpha | beta | balanced weights a | uneven weights b | thresholds |
|---|---|---|---|---|---|
| chen | 99/100 | 3/10 | (3/5, 2/5) | (4/5, 1/5) | 15.5 and 21 |
| low | 49/50 | 3/5 | (1/2, 1/2) | (1/4, 3/4) | 14.75 and 19 |

The chen case uses the allocations (2,3) and (1,4) simulated by Chen, Hu, Shneer and Zou (J. Appl. Probab. 2026, doi:10.1017/jpr.2026.10138, Section 4), with the index raised to 0.99. Both programs produce deterministic bounds; no random samples enter.

## Transform and bounds

Let U be uniform on (-pi/2, pi/2) and V uniform on (0,1), independent; E = -log V; m = beta tan(pi alpha/2); theta = alpha U + arctan m; gamma = (1-alpha)/alpha. The Chambers-Mallows-Stuck representation recalled in Appendix B of Chen et al. gives the signed variable as g(U) E^(-gamma), where

    g(U) = (1+m^2)^(1/(2 alpha)) sin(theta) [cos U]^(-1/alpha) [cos(U-theta)]^gamma.

The angular factor g is strictly increasing. Put A = tan U and B = tan(U - theta); both cosines are positive on the open angular interval. Where sin theta != 0,

    alpha g'(U)/g(U) = alpha^2 cot theta + A - (1-alpha)^2 B = [alpha^2 + (A - (1-alpha) B)^2] / (A - B),

and A - B = sin theta / [cos U cos(U - theta)], so the derivative is positive on either side of the unique zero of g, and positive at the zero by differentiating sin theta. At the angular endpoints g tends to opposite infinities because the skewness is interior. So |g| has a single minimum, zero. The exponential factor (-log V)^(-gamma) is increasing and positive in V.

`code/finite_witness.py` (angular-endpoint method) partitions the U and V intervals into rectangles of exactly known rational mass. It bounds |g| on each angular cell by its endpoint values (and by 0 from below when the cell may contain the sign change), and the exponential factor by its endpoint values. Elementary functions use 45-digit mpmath interval arithmetic.

`code/mpfi_check.cpp` (whole-cell method) instead encloses the entire substituted formula on each closed interior angular cell with 160-bit MPFI interval arithmetic. It does not use the monotonicity of g. It assigns the full range [0, infinity) to the first and last angular cells and to the first and last exponential cells. Its angular grid has twice the resolution of the Python grid.

Both implementations round nonnegative factor bounds outwards at one part in a million. A lower factor bound above 1000 may be weakened to 1000; such an upper bound is replaced by infinity. Products of factor bounds use integer arithmetic and are rounded outwards to a spatial grid of size 1/1000. The last spatial cell, 110, represents every value that could not be bounded more closely. It exceeds every threshold divided by the smallest weight in either case (chen: 21/(1/5) = 105 < 110; low: 19/(1/4) = 76 < 110), and the programs check this. So clipping to the sentinel cannot turn an excluded point into an included one.

For independent copies the histogram counts multiply. Replacing each folded variable by its upper bound in every rectangle gives a lower bound on the CDF; replacing it by its lower bound gives an upper bound. The integer counts sum the feasible pairs by a cumulative histogram. Every check in both programs exits with a nonzero status on failure; neither relies on `assert` (Python) or `NDEBUG`-sensitive assertions (C++).

## Reproduction

From the package root:

    python3 code/finite_witness.py --case chen --output results/witness-chen.json
    python3 code/finite_witness.py --case low  --output results/witness-low.json
    c++ -O2 -std=c++17 code/mpfi_check.cpp -lmpfi -lmpfr -lgmp -o mpfi_check
    ./mpfi_check chen
    ./mpfi_check low

On macOS with Homebrew add `-I/opt/homebrew/include -L/opt/homebrew/lib`. On Linux systems that have the runtime libraries but no MPFI development headers, the source supplies the small public C ABI subset it needs; link with `-l:libmpfi.so.0 -l:libmpfr.so.6 -lgmp`.

## Reported enclosures

Entries are integer multiples of 10^-7, rounded outwards. At each threshold the two enclosures are disjoint.

| case | threshold | weights | angular-endpoint method | whole-cell MPFI method |
|---|---:|---|---:|---:|
| chen | 15.5 | 3:2 | [426792, 428335] | [426533, 429177] |
| chen | 15.5 | 4:1 | [422980, 424276] | [422653, 425070] |
| chen | 21 | 3:2 | [7763996, 7768251] | [7762837, 7770004] |
| chen | 21 | 4:1 | [7799086, 7803410] | [7798031, 7805052] |
| low | 14.75 | 1:1 | [172434, 173227] | [172392, 173557] |
| low | 14.75 | 1:3 | [170815, 171486] | [170737, 171801] |
| low | 19 | 1:1 | [3075558, 3086885] | [3073853, 3088886] |
| low | 19 | 1:3 | [3225224, 3236289] | [3223590, 3238210] |

Certified separations (angular-endpoint method): chen, at 15.5 the balanced CDF exceeds the uneven one by at least (426792 - 424276)/10^7 = 0.0002516, and at 21 it is smaller by at least (7799086 - 7768251)/10^7 = 0.0030835; low, at 14.75 the balanced CDF exceeds the uneven one by at least (172434 - 171486)/10^7 = 0.0000948, and at 19 it is smaller by at least (3225224 - 3086885)/10^7 = 0.0138339.

The results rely on the cited analytic representation and on the interval libraries. The two programs share the representation but not the enclosure method; their agreement checks the numerical implementation. The asymptotic theorem proves failure of the conjectured order without either program.
