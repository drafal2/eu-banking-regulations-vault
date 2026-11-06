---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 3"
chapter_name: "Internal Ratings Based Approach"
section: "Section 2"
section_name: "Calculation of risk-weighted exposure amounts"
sub_section: "Sub-section 2"
sub_section_name: "Calculation of risk-weighted exposure amounts for credit risk"
article: "154"
article_title: "Risk-weighted exposure amounts for retail exposures"
description: "CRR Article 154: Risk-weighted exposure amounts for retail exposures"
tags: ["crr", "article", "part-three", "title-ii", "chapter-3", "section-2", "sub-section-2"]
amended_by: ["C2", "M5", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "234-236"
timestamp: 2026-11-06
---

# Article 154 - Risk-weighted exposure amounts for retail exposures

1. The risk-weighted exposure amounts for retail exposures shall be calculated in accordance with the following formulae:

$$
\text{Risk} - \text{weighted exposure amount} = RW \cdot \text{exposure value}
$$

where the risk weight RW is defined as follows:

(i) if PD = 1, i.e., for defaulted exposures, RW shall be

$$
RW = \max\left\{0;\ 12.5 \cdot \left(LGD - EL_{BE}\right)\right\};
$$

where $EL_{BE}$ shall be the institution's best estimate of expected loss for the defaulted exposure in accordance with Article 181(1)(h);

(ii) if PD < 1, then:

$$
RW = \left( LGD \cdot N\left( \frac{1}{\sqrt{1-R}} \cdot G(PD) + \sqrt{\frac{R}{1-R}} \cdot G(0{,}999) \right) - LGD \cdot PD \right) \cdot 12{,}5
$$

where:

$N$ = the cumulative distribution function for a standard normal random variable, i.e. N(x) equals the probability that a normal random variable with mean of 0 and variance of 1, is less than or equal to x;

$G$ = the inverse cumulative distribution function for a standard normal random variable, i.e. if x = G(z), x is the value such that N(x) = z;

$R$ = the coefficient of correlation, which is defined as:

$$
R = 0{,}03 \cdot \frac{1 - e^{-35 \cdot PD}}{1 - e^{-35}} + 0{,}16 \cdot \left( 1 - \frac{1 - e^{-35 \cdot PD}}{1 - e^{-35}} \right)
$$

__________

3. For retail exposures that are not in default and are secured or partially secured by residential property, a coefficient of correlation R of 0,15 shall replace the figure produced by the coefficient of correlation formula in paragraph 1.

The risk weight calculated for an exposure partially secured by residential property pursuant to paragraph 1, point (ii), taking into account a coefficient of correlation R as set out in the first subparagraph of this paragraph, shall be applied both to the secured and the unsecured part of that exposure.

4. For QRREs that are not in default, a coefficient of correlation R of 0,04 shall replace the figure produced by the coefficient of correlation formula in paragraph 1.

Competent authorities shall review the relative volatility of loss rates across QRREs belonging to the same type of exposures, as well as across the aggregate QRRE exposure class, and shall share information on the typical characteristics of qualifying revolving retail loss rates with Member States and with EBA.

5. To be eligible for the retail treatment, purchased receivables shall comply with the requirements set out in Article 184 and the following conditions:

(a) the institution has purchased the receivables from unrelated third party sellers, and its exposure to the obligor of the receivable does not include any exposures that are directly or indirectly originated by the institution itself;

(b) the purchased receivables shall be generated on an arm's-length basis between the seller and the obligor. As such, inter-company accounts receivables and receivables subject to contra-accounts between firms that buy and sell to each other are ineligible;

(c) the purchasing institution has a claim on all proceeds from the purchased receivables or a pro-rata interest in the proceeds; and

(d) the portfolio of purchased receivables is sufficiently diversified.

6. For purchased retail receivables, refundable purchase price discounts, collaterals or partial guarantees that provide first loss protection for default losses, dilution losses, or both, may be treated as a first loss protection by the purchaser of the receivables or by the beneficiary of the collateral or of the partial guarantee in accordance with Subsections 2 and 3 of Section 3 of Chapter 5. The seller providing the refundable purchase price discount and the provider of a collateral or a partial guarantee shall treat those as an exposure to a first loss position in accordance with Subsections 2 and 3 of Section 3 of Chapter 5.

7. For hybrid pools of purchased retail receivables where purchasing institutions cannot separate exposures secured by immovable property collateral and qualifying revolving retail exposures from other retail exposures, the retail risk weight function producing the highest capital requirements for those exposures shall apply.

__________
