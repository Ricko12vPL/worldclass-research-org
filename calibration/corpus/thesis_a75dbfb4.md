# Replicating the Fama-French Three-Factor Model: Time-Series Alphas and the GRS Joint Test on 25 Size-by-Book-to-Market Portfolios

## Section 1 Motivation

The three-factor asset-pricing model of Fama and French (1993) is among the most heavily cited empirical results in finance. Its central claim is that a market factor, a size factor (SMB, small-minus-big), and a value factor (HML, high-minus-low book-to-market) jointly explain the cross-section of average returns on diversified equity portfolios, leaving intercepts (pricing errors, or "alphas") that are jointly indistinguishable from zero. Because both the factor returns and the test-asset portfolios are published and maintained at no charge, this result is an unusually transparent target for reproduction. The objective here is not novelty: it is to re-derive the original time-series regressions and the joint test of the alphas from the public data, and to confirm that the qualitative conclusion - small economically modest pricing errors that are not jointly significant over the canonical sample - is recoverable with fully documented code. A clean reproduction also serves as a calibration baseline: if the public pipeline cannot reproduce a textbook result, downstream extensions built on it are not trustworthy.

## Section 2 Method

For each of the 25 portfolios formed on size and book-to-market (the 5x5 grid), we estimate the time-series regression

R_it - R_ft = a_i + b_i (R_Mt - R_ft) + s_i SMB_t + h_i HML_t + e_it,

where R_it is the portfolio return, R_ft the risk-free rate, and the three regressors are the market excess return, SMB, and HML. Estimation is ordinary least squares per portfolio. Factor risk premia (the time-series means of the three factors) are reported with heteroskedasticity- and autocorrelation-consistent standard errors following Newey and West (1987), using a lag length chosen by the standard T^(1/4) rule and reported explicitly rather than tuned.

The primary inference is the joint test that all 25 intercepts equal zero. We use the finite-sample F-statistic of Gibbons, Ross, and Shanken (1989), which under the null is distributed F(N, T - N - K) with N = 25 test assets and K = 3 factors. The GRS statistic is the correct way to test 25 intercepts simultaneously; testing each alpha with a separate t-test would inflate the family-wise error rate across 25 comparisons. The single joint test is therefore the headline result.

## Section 3 Validation design

The design is descriptive time-series estimation, so the relevant validity concerns are sample selection, multiple comparisons, and look-ahead bias, not predictive generalization. We address each explicitly. (1) Sample window is pre-specified before estimation - the canonical July 1963 to December 1991 window of the original study is the confirmatory sample; any later window is reported separately and labeled as an extension, never substituted to improve the verdict. (2) Multiple testing is handled at the design level by using the GRS joint statistic as the single confirmatory inference. If individual portfolio alphas are inspected for description, their t-statistics are accompanied by a Benjamini and Hochberg (1995) false-discovery-rate adjustment, and these per-portfolio results are explicitly secondary. (3) There is no leakage: every regressor is contemporaneous with the dependent variable, factors and test assets are constructed by the data provider (not by us), and no portfolio is re-sorted using future information. The GRS distributional assumptions (conditional homoskedasticity, multivariate normality of residuals) are checked, and we report the Newey-West-robust factor inference alongside as a sensitivity check.

## Section 4 Data

All inputs come from the Kenneth R. French Data Library at the Tuck School of Business (Dartmouth): the monthly "Fama/French 3 Factors" file (Mkt-RF, SMB, HML, RF) and the monthly "25 Portfolios Formed on Size and Book-to-Market (5x5)" value-weighted returns file. The data are downloadable free of charge for research use; the files carry the notice "Copyright Eugene F. Fama and Kenneth R. French" and are redistributed by the library at no cost under its stated free-research-use terms. We pin the exact file vintage by recording the download date and the file header, because the library revises history as underlying CRSP/Compustat data are restated; the recorded vintage, not "latest", defines the reproduction.

## Section 5 Citations and claims

- Fama, E. F., and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. Journal of Financial Economics, 33(1), 3-56. Supports the model specification and the claim that the three factors price the 25 portfolios with jointly small intercepts. Evidence tier: empirical.
- Gibbons, M. R., Ross, S. A., and Shanken, J. (1989). A test of the efficiency of a given portfolio. Econometrica, 57(5), 1121-1152. Supports the F(N, T-N-K) joint test of the intercepts. Evidence tier: proof (finite-sample distribution derived analytically).
- Newey, W. K., and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica, 55(3), 703-708. Supports the HAC standard errors on the factor premia. Evidence tier: proof.
- Benjamini, Y., and Hochberg, Y. (1995). Controlling the false discovery rate. Journal of the Royal Statistical Society, Series B, 57(1), 289-300. Supports the multiplicity correction for the secondary per-portfolio alphas. Evidence tier: proof.

Each claim in the analysis maps to one of these sources or to the recorded data vintage; no number is reported without a provenance pointer.

## Section 6 Reproducibility plan

The deliverable is a single notebook plus a thin library. Steps: (1) download both French files programmatically, verify against a stored SHA-256 checksum, and log the vintage; (2) parse, align dates, and convert percentage returns to decimals; (3) run the 25 OLS regressions and assemble the 25-vector of alphas and the residual covariance matrix; (4) compute the GRS statistic, its F p-value, and the factor-premium Newey-West t-statistics; (5) emit a results table and a figure of alphas with FDR-adjusted intervals, each cell traceable to a code line. The environment is captured in a lockfile (exact library versions), a fixed random seed is unnecessary because the pipeline is deterministic, and a single command regenerates every table and figure from the raw downloads. Expected outcome: a GRS test that does not reject the null at conventional levels over the confirmatory window, reproducing the original qualitative conclusion within rounding of the published figures.
