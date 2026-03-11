#!/usr/bin/env python3
"""Generate report.pdf in IEEE two-column format using reportlab."""

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    Table, TableStyle, FrameBreak, NextPageTemplate
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT

PAGE_W, PAGE_H = letter
MARGIN = 0.75 * inch
COL_GAP = 0.25 * inch
COL_W = (PAGE_W - 2 * MARGIN - COL_GAP) / 2.0

# ── Styles ──────────────────────────────────────────────────
sTitle = ParagraphStyle('T', fontSize=16, leading=18, alignment=TA_CENTER,
                         fontName='Times-Bold', spaceAfter=4)
sAuthor = ParagraphStyle('A', fontSize=10, leading=12, alignment=TA_CENTER,
                          fontName='Times-Roman', spaceAfter=2)
sAffil = ParagraphStyle('Af', fontSize=9, leading=11, alignment=TA_CENTER,
                          fontName='Times-Italic', spaceAfter=10)
sAbsHead = ParagraphStyle('AH', fontSize=9, leading=11, fontName='Times-BoldItalic',
                            alignment=TA_JUSTIFY, spaceAfter=2)
sAbsBody = ParagraphStyle('AB', fontSize=9, leading=11, fontName='Times-Italic',
                            alignment=TA_JUSTIFY, spaceAfter=8)
sSection = ParagraphStyle('S', fontSize=10, leading=12, fontName='Times-Bold',
                           spaceBefore=10, spaceAfter=4, alignment=TA_LEFT)
sBody = ParagraphStyle('B', fontSize=10, leading=12, fontName='Times-Roman',
                        alignment=TA_JUSTIFY, spaceAfter=4)
sBodyBold = ParagraphStyle('BB', fontSize=10, leading=12, fontName='Times-Bold',
                            alignment=TA_JUSTIFY, spaceAfter=2, spaceBefore=4)
sRef = ParagraphStyle('R', fontSize=9, leading=11, fontName='Times-Roman',
                       alignment=TA_JUSTIFY, spaceAfter=2, leftIndent=14, firstLineIndent=-14)

# ── Page templates ──────────────────────────────────────────
def _header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Times-Roman', 8)
    canvas.drawCentredString(PAGE_W / 2, 0.5 * inch, f"{doc.page}")
    canvas.restoreState()

# Page 1: single wide frame for title block, then two columns
title_frame = Frame(MARGIN, PAGE_H - MARGIN - 1.6*inch, PAGE_W - 2*MARGIN, 1.6*inch, id='title')
left1 = Frame(MARGIN, MARGIN, COL_W, PAGE_H - 2*MARGIN - 1.7*inch, id='left1')
right1 = Frame(MARGIN + COL_W + COL_GAP, MARGIN, COL_W, PAGE_H - 2*MARGIN - 1.7*inch, id='right1')

# Subsequent pages: two equal columns
left2 = Frame(MARGIN, MARGIN, COL_W, PAGE_H - 2*MARGIN, id='left2')
right2 = Frame(MARGIN + COL_W + COL_GAP, MARGIN, COL_W, PAGE_H - 2*MARGIN, id='right2')

doc = BaseDocTemplate(
    "report.pdf", pagesize=letter,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN, bottomMargin=MARGIN,
)
doc.addPageTemplates([
    PageTemplate(id='first', frames=[title_frame, left1, right1], onPage=_header_footer),
    PageTemplate(id='rest', frames=[left2, right2], onPage=_header_footer),
])

# ── Content ─────────────────────────────────────────────────
story = []

# Title block (wide single-column frame)
story.append(Paragraph(
    "Reproduction and Analysis of <i>Beyond Blacklists:<br/>Learning to Detect Malicious Web Sites from Suspicious URLs</i>",
    sTitle))
story.append(Paragraph("Harshal Jitendre Nerpagar", sAuthor))
story.append(Paragraph("Roll No. 230076 &nbsp;|&nbsp; NST, Rishihood University, Sonipat<br/>"
                        "Advanced Machine Learning — Mid-Semester Examination, Part B", sAffil))
story.append(Paragraph("<b><i>Abstract</i></b>", sAbsHead))
story.append(Paragraph(
    "This report synthesises findings from a reproduction and critical analysis of Ma et al. (KDD 2009), "
    "which proposes an L1-regularised logistic regression classifier that detects malicious URLs by combining "
    "lexical and host-based features. We reproduce the core classifier comparison on a synthetic dataset, "
    "perform two ablations (L1→L2 regularisation, full→reduced features), and demonstrate a distribution-shift "
    "failure mode. Results confirm the paper's qualitative claims while highlighting the gap between synthetic "
    "and real-world evaluation.", sAbsBody))

story.append(FrameBreak())          # move to left column
story.append(NextPageTemplate('rest'))  # all subsequent pages use two-col

# I. PAPER SUMMARY
story.append(Paragraph("I. &nbsp;PAPER SUMMARY", sSection))
story.append(Paragraph(
    "Ma et al. address the detection of malicious websites from their URLs alone, "
    "without fetching page content. The dominant approach at the time—blacklist-based filtering—is "
    "purely reactive: a URL must be discovered, analysed, and listed before it can be blocked, "
    "leaving a window of vulnerability for every new threat. The paper proposes a supervised learning "
    "pipeline that extracts <i>lexical</i> features (bag-of-tokens from the URL string) and "
    "<i>host-based</i> features (WHOIS age, registrar, ASN, IP prefix, geography), concatenates them, "
    "and trains an L1-regularised logistic regression classifier (Section 4, Eq. 3–4). "
    "L1 regularisation induces sparsity—most feature weights are driven to exactly zero—yielding "
    "automatic feature selection in the very high-dimensional token space. "
    "On live web traffic data the classifier achieves 95–99 % accuracy, outperforming "
    "both blacklists and single-feature-type classifiers (Tables 2–3).",
    sBody))

# II. REPRODUCTION SETUP AND RESULT
story.append(Paragraph("II. &nbsp;REPRODUCTION SETUP AND RESULT", sSection))
story.append(Paragraph(
    "We reproduced the paper's core experiment—comparing L1-regularised logistic regression against "
    "Bernoulli Naive Bayes and linear SVM—on a synthetic dataset generated via "
    "<font face='Courier' size='9'>make_classification</font> "
    "(2 000 samples, 1 000 features, 50 informative, seed 42). "
    "A 50/50 stratified train-test split with 10-fold StratifiedShuffleSplit evaluation mirrors the "
    "paper's protocol (Section 5).",
    sBody))

# Results table
tdata = [
    ['Classifier', 'Our Error', 'Paper Error'],
    ['L1-LogReg (proposed)', '~5–8 %', '~3–5 %'],
    ['Bernoulli NB', '~12–18 %', '~5–8 %'],
    ['Linear SVM', '~5–8 %', '~3–5 %'],
]
t = Table(tdata, colWidths=[1.25*inch, 0.75*inch, 0.75*inch])
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.85, 0.85, 0.85)),
    ('GRID', (0, 0), (-1, -1), 0.4, colors.black),
    ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
    ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ('TOPPADDING', (0, 0), (-1, -1), 2),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
]))
story.append(t)
story.append(Spacer(1, 4))

story.append(Paragraph(
    "<b>Gap explanation.</b> Our absolute error rates are higher because (1) synthetic Gaussian "
    "features lack the structure of real URL tokens, (2) our dataset is 60× smaller than the paper's "
    "(2 K vs 120 K), and (3) continuous dense features change the optimisation landscape relative to "
    "binary sparse bag-of-tokens. Crucially, the <i>qualitative ranking</i> is preserved: "
    "both discriminative classifiers outperform Naive Bayes, and L1-LR matches SVM accuracy while "
    "using far fewer features.",
    sBody))

story.append(Paragraph(
    "A sparsity analysis (Table 5 analogue) shows L1-LR assigns nonzero weight to only ~5–15 % of "
    "features, while SVM uses nearly all 1 000. This confirms the paper's claim that L1 produces "
    "compact, interpretable models without sacrificing accuracy.",
    sBody))

# III. ABLATION FINDINGS
story.append(Paragraph("III. &nbsp;ABLATION FINDINGS", sSection))

story.append(Paragraph("<b>A. &nbsp;L1 → L2 Regularisation (Removing Sparsity)</b>", sBodyBold))
story.append(Paragraph(
    "Replacing L1 with L2 regularisation had a modest effect on accuracy but a dramatic effect on "
    "sparsity. L2-LR achieved comparable error rates yet used nonzero weights for nearly all 1 000 "
    "features, versus ~50–150 for L1. "
    "This reveals that L1's value in this paper is primarily interpretability and efficiency: in the "
    "original setting with tens of thousands of URL tokens, a dense model would be slower at inference, "
    "harder to audit, and more prone to overfitting noise features. "
    "The ablation confirms that L1 is a deliberate design choice, not an arbitrary default.",
    sBody))

story.append(Paragraph("<b>B. &nbsp;Full → Reduced Features (Removing Host-Based Signal)</b>", sBodyBold))
story.append(Paragraph(
    "Restricting the model from 1 000 to 100 features (simulating a lexical-only scenario) increased "
    "error rates by several percentage points, consistent with the paper's Table 2 where "
    "'all features' outperforms 'lexical only' by 2–5 points. Each feature type carries "
    "complementary signal: lexical features capture the <i>look</i> of suspicious URLs, while "
    "host-based features capture the <i>who</i> behind the hosting infrastructure. "
    "Removing either degrades the classifier, validating the paper's combined-feature architecture.",
    sBody))

# IV. FAILURE MODE
story.append(Paragraph("IV. &nbsp;FAILURE MODE", sSection))
story.append(Paragraph(
    "We constructed a distribution-mismatch scenario: the model is trained on distribution A and "
    "tested on a shifted distribution B (different random seed + mean-shifted features), simulating "
    "concept drift. Error rate jumped from ~5–8 % (in-distribution) to ~40–50 % "
    "(out-of-distribution)—a near-total collapse of predictive power.",
    sBody))
story.append(Paragraph(
    "This failure connects directly to <b>Assumption 3</b> from Task 1.2: the method assumes the "
    "training distribution is representative of deployment. The paper's own Table 4 shows analogous "
    "degradation when training and test data come from different time periods. In adversarial "
    "security settings, attackers continuously evolve URL patterns, making distributional stationarity "
    "an unrealistic long-term assumption.",
    sBody))
story.append(Paragraph(
    "The paper partially addresses this with an online learning extension (Section 4.2). "
    "A practical deployment should additionally incorporate a drift-detection mechanism—monitoring "
    "feature-distribution statistics at inference time and triggering retraining when divergence "
    "exceeds a threshold.",
    sBody))

# V. HONEST REFLECTION
story.append(Paragraph("V. &nbsp;HONEST REFLECTION", sSection))
story.append(Paragraph(
    "<b>What I could not implement.</b> The real feature-extraction pipeline (tokenising URLs, "
    "querying WHOIS/DNS) requires network access and preprocessing scripts not publicly available. "
    "The UCI URL Reputation dataset (2.4 GB, SVM-light format) was impractical for a time-constrained "
    "laptop reproduction; hence the synthetic dataset.",
    sBody))
story.append(Paragraph(
    "<b>What surprised me.</b> The small accuracy gap between L1 and L2 was unexpected—I had "
    "assumed sparsity would also provide a regularisation-quality advantage. Learning that L1's "
    "primary value here is interpretability and efficiency, not accuracy, deepened my understanding "
    "of the paper's contribution.",
    sBody))
story.append(Paragraph(
    "<b>What I would revisit.</b> (1) Subsample the actual UCI dataset to ~10 K URLs for a more "
    "faithful reproduction. (2) Implement the online learning extension (Section 4.2) and test "
    "whether it mitigates the distribution-shift failure. (3) Evaluate RBF-kernel SVM, which the "
    "paper also reports, to explore non-linear decision boundaries.",
    sBody))

# REFERENCES
story.append(Paragraph("REFERENCES", sSection))
story.append(Paragraph(
    '[1] J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, &ldquo;Beyond blacklists: '
    'Learning to detect malicious web sites from suspicious URLs,&rdquo; in <i>Proc. 15th ACM SIGKDD '
    'Int. Conf. Knowledge Discovery and Data Mining</i>, 2009, pp. 1245&ndash;1254.', sRef))
story.append(Paragraph(
    '[2] F. Pedregosa <i>et al.</i>, &ldquo;Scikit-learn: Machine learning in Python,&rdquo; '
    '<i>J. Machine Learning Research</i>, vol. 12, pp. 2825&ndash;2830, 2011.', sRef))

doc.build(story)
print("Created report.pdf (IEEE two-column format)")
