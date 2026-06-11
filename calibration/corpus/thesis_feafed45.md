# Reproducing Support-Vector Regression of Wine Quality from Physicochemical Properties with Tolerance-Based Accuracy and Nested Cross-Validation

## Section 1 Motivation

Cortez et al. (2009) modeled human wine-taste preferences from routine physicochemical laboratory measurements and reported that a support-vector machine outperforms multiple linear regression and a neural network at predicting a 0-10 sensory quality score, evaluated with a tolerance-based accuracy criterion. The dataset they released - red and white "Vinho Verde" samples - has become a standard public regression benchmark. The objective here is a faithful reproduction of the headline comparison: that support-vector regression predicts the quality score more accurately than ordinary linear regression under the same tolerance-accuracy evaluation, modeling the red and white sets separately as in the original work. This is a reproduction, not an extension; its value is a documented, leakage-free pipeline that recovers a published applied-machine-learning result on openly licensed data.

## Section 2 Method

The target is the integer sensory quality score; predictors are the 11 physicochemical features (for example fixed and volatile acidity, residual sugar, chlorides, sulphates, alcohol). Red and white wines are modeled in separate pipelines because they differ in feature distributions and were reported separately by the original authors. We compare two regressors: support-vector regression with an RBF kernel and, as the reference, multiple linear regression; a regression tree is included as a secondary comparator. Following the original framing, accuracy is summarized two ways: the mean absolute deviation (MAD) between predicted and true scores, and the tolerance accuracy T_T, the fraction of predictions falling within a fixed tolerance T of the true score (we report T = 0.5 and T = 1.0, matching the rounded-prediction interpretation used by Cortez et al.). All features are standardized; the score is kept on its original scale.

## Section 3 Validation design

Generalization is estimated with nested cross-validation. An outer repeated stratified k-fold loop (stratified on the discrete quality score to keep rare high/low grades represented) estimates out-of-sample accuracy, and an inner k-fold loop on each outer training partition tunes the support-vector hyperparameters (C, gamma, epsilon) by grid search. Feature standardization is fit on the inner/outer training partition only and applied to the held-out partition, so scaling never sees test rows; hyperparameters are selected without touching outer-test folds. This nested structure removes the optimistic bias that arises when one set of folds is used both to tune and to report. Stratifying the folds by the quality score controls variance in the estimate, consistent with the recommendation of Kohavi (1995). Because the comparison set (SVR versus linear regression versus tree) and the metrics are fixed before running, there is no metric or model fishing. Red and white results are reported separately and never pooled to flatter either model. As a robustness check we additionally report root-mean-square error alongside MAD.

## Section 4 Data

The data are the Wine Quality dataset from the UCI Machine Learning Repository (creators: Cortez, Cerdeira, Almeida, Matos, and Reis; donated 2009), comprising 1599 red and 4898 white samples, each with 11 physicochemical features and one sensory quality target. The dataset is distributed under the Creative Commons Attribution 4.0 International license (CC BY 4.0), permitting sharing and adaptation with attribution. We pin the dataset by repository ID and a checksum of each downloaded file and record the exact column order and target name, so the snapshot is fixed rather than dependent on a moving download.

## Section 5 Citations and claims

- Cortez, P., Cerdeira, A., Almeida, F., Matos, T., and Reis, J. (2009). Modeling wine preferences by data mining from physicochemical properties. Decision Support Systems, 47(4), 547-553. Supports the target claim that support-vector regression beats linear regression under tolerance accuracy, and supports the dataset description. Evidence tier: empirical.
- Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection. Proceedings of the 14th IJCAI, 1137-1143. Supports the stratified k-fold cross-validation choice. Evidence tier: empirical.
- Kelly, M., Longjohn, R., and Nottingham, K. (maintainers). The UCI Machine Learning Repository. Supports the data source and its CC BY 4.0 licensing. Evidence tier: empirical (repository metadata).

Each reported accuracy and error number maps to an outer-fold prediction table emitted by the harness; tolerance-accuracy definitions follow the cited original paper exactly.

## Section 6 Reproducibility plan

The deliverable is a two-pipeline (red, white) harness driven by a manifest holding dataset IDs, checksums, the metric tolerances, and the hyperparameter grids. One command: (1) downloads and verifies both files; (2) for each color, runs repeated stratified nested cross-validation with a fixed global seed so all fold assignments are deterministic; (3) fits SVR, linear regression, and the regression tree, fitting scalers inside training folds only; (4) computes MAD, RMSE, and tolerance accuracy at T = 0.5 and T = 1.0 per outer fold and aggregates with dispersion; (5) writes the comparison table and renders predicted-versus-actual and residual figures. The environment is captured in a lockfile. Expected outcome: support-vector regression attains lower MAD and higher tolerance accuracy than multiple linear regression on both the red and white sets, reproducing the qualitative ordering reported by Cortez et al. (2009).
