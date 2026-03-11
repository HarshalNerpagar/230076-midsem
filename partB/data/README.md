# Dataset Description

## Synthetic URL Classification Dataset

**Source:** Generated programmatically using `sklearn.datasets.make_classification` in `task_2_1.ipynb`.

**Why synthetic?** The original paper (Ma et al., KDD 2009) uses a proprietary crawl of ~120,000 URLs with lexical and host-based features. The UCI ML Repository hosts a related dataset, but it is 2.4 GB in SVM-light format — impractical for a laptop-based reproduction. Instead, we generate a synthetic binary classification dataset that mirrors the key statistical properties of the original problem:

- **Samples:** 2,000 (1,000 per class) — enough for stable 10-fold evaluation
- **Features:** 1,000 total, 50 informative — mimics the high-dimensional, sparse feature space of bag-of-tokens URL representations (Section 3.1 of the paper)
- **Class balance:** 50/50 — the paper balances malicious and benign URLs for evaluation
- **Train/test split:** 50/50 — matches the paper's protocol (Section 5, Table 2)

**Files produced:**
- `X_train.npy`, `X_test.npy` — feature matrices
- `y_train.npy`, `y_test.npy` — binary labels (0 = benign, 1 = malicious)

**Limitations compared to original data:**
- No real lexical structure (tokens, n-grams) — features are random Gaussian, not bag-of-words
- No host-based features (WHOIS, IP, geography) — the two feature groups cannot be separated
- Correlation structure differs — real URL features have domain-specific correlations

**Random seed:** 42 (set globally for reproducibility)

**How to regenerate:** Run `task_2_1.ipynb` from top to bottom. No manual steps or downloads required.
