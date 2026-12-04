# W2 result — joint score distribution, not one universal phase line

The exact counterexample and order-statistic expressions are in [THEORY.md](THEORY.md). This is a falsification of the proposed sufficient three-number law, not a failure of compile-before-select.

[Four-domain finite-pool curves](finite_pool_cost_curves.pdf) compare expected compiled quality at equal nominal fixed cost under uniform subsampling (50 raw proposals + one finish versus K finished drafts). Raw and finished scores from actual archived pools, no new inference. All invalid original circuits retained as score100; strict inversion means even all tied raw minima miss the finished best.

| Bank | Strict inversion roots | First tested ratio beyond crossover (f/g) | Qualifier |
|---|---:|---:|---|
| Gold8 | 49/100 | 4.60 | K falls from 10 to 9 |
| Fresh GL8 | 47/100 | 5.23 | K falls from 9 to 8 |
| Clustered TSP50 | 28/64 | 7.20 | K falls from 7 to 6 |
| Uniform TSP50 | 6/64 | 1.46 | K falls from 21 to 20 |

Primary plotted endpoint is mean per-root relative quality gap, not ratio of aggregate mean costs. The curves are monotone stepwise because K decreases, and their crossings are grid brackets, not measured wall times. TSP gains are very small in absolute magnitude and a classical rival wins the prior use case. No synthetic labels or fitted separating boundary. These are development-bank comparisons separate from locked seed191765. Exact data and source hashes: finite_pool_results.json; code independently validates its combinatorial expectation against exhaustive subsets on a toy pool. A prospective calibrated scheduling decision, including stochastic repeat evaluation, remains W2 follow-up.
