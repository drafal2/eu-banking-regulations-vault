---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 6"
chapter_name: "Counterparty credit risk"
section: "Section 6"
section_name: "Internal Model Method"
article: "284"
article_title: "Exposure value"
description: "CRR Article 284: Exposure value"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-6"]
amended_by: ["C2", "C3"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "418-420"
timestamp: 2026-11-06
---

# Article 284 - Exposure value

1. Where an institution is permitted, in accordance with Article 283(1), to use the IMM to calculate the exposure value of some or all transactions mentioned in that paragraph, it shall measure the exposure value of those transactions at the level of the netting set.

The model used by the institution for that purpose shall:

(a) specify the forecasting distribution for changes in the market value of the netting set attributable to joint changes in relevant market variables, such as interest rates, foreign exchange rates;

(b) calculate the exposure value for the netting set at each of the future dates on the basis of the joint changes in the market variables.

2. In order for the model to capture the effects of margining, the model of the collateral value shall meet the quantitative, qualitative and data requirements for the IMM in accordance with this Section and the institution may include in its forecasting distributions for changes in the market value of the netting set only eligible financial collateral as referred to in Articles 197 and 198 and points (c) and (d) of Article 299(2).

3. The own funds requirement for counterparty credit risk with respect to the CCR exposures to which an institution applies the IMM, shall be the higher of the following:

(a) the own funds requirement for those exposures calculated on the basis of Effective EPE using current market data;

(b) the own funds requirement for those exposures calculated on the basis of Effective EPE using a single consistent stress calibration for all CCR exposures to which they apply the IMM.

4. Except for counterparties identified as having Specific Wrong-Way risk that fall within the scope of Article 291(4) and (5), institutions shall calculate the exposure value as the product of alpha ($\alpha$) times Effective EPE, as follows:

$$
\text{Exposure value} = \alpha \cdot \text{Effective} EPE
$$

where:

$\alpha$ = 1.4, unless competent authorities require a higher $\alpha$ or permit institutions to use their own estimates in accordance with paragraph 9;

Effective EPE shall be calculated by estimating expected exposure (EEt) as the average exposure at future date t, where the average is taken across possible future values of relevant market risk factors.

The model shall estimate EE at a series of future dates t1, t2, t3, etc.

5. Effective EE shall be calculated recursively as:

$$
\text{Effective } EE_{t_{k}} = \max\left\{ \text{Effective } EE_{t_{k-1}},\ EE_{t_{k}} \right\}
$$

where:

the current date is denoted as $t_{0}$;

Effective $EE_{t 0}$ equals current exposure.

6. Effective EPE is the average Effective EE during the first year of future exposure. If all contracts in the netting set mature within less than one year, EPE shall be the average of EE until all contracts in the netting set mature. Effective EPE shall be calculated as a weighted average of Effective EE:

$$
\text{Effective } EPE = \frac{1}{\min\{1\ \text{year},\ \text{maturity}\}} \cdot \sum_{k=1}^{\min\{1\ \text{year},\ \text{maturity}\}} \text{Effective } EE_{t_{k}} \cdot \Delta t_{k}
$$

where the weights $\Delta t_{k} = t_{k} - t_{k-1}$ allow for the case when future exposure is calculated at dates that are not equally spaced over time.

7. Institutions shall calculate EE or peak exposure measures on the basis of a distribution of exposures that accounts for the possible non-normality of the distribution of exposures.

8. An institution may use a measure of the distribution calculated by the IMM that is more conservative than $\alpha$ multiplied by Effective EPE as calculated in accordance with the equation in paragraph 4 for every counterparty.

9. Notwithstanding paragraph 4, competent authorities may permit institutions to use their own estimates of alpha, where:

(a) alpha shall equal the ratio of internal capital from a full simulation of CCR exposure across counterparties (numerator) and internal capital based on EPE (denominator);

(b) in the denominator, EPE shall be used as if it were a fixed outstanding amount.

When estimated in accordance with this paragraph, alpha shall be no lower than 1,2.

10. For the purposes of an estimate of alpha under paragraph 9, an institution shall ensure that the numerator and denominator are calculated in a manner consistent with the modelling methodology, parameter specifications and portfolio composition. The approach used to estimate $\alpha$ shall be based on the institution's internal capital approach, be well documented and be subject to independent validation. In addition, an institution shall review its estimates of alpha on at least a quarterly basis, and more frequently when the composition of the portfolio varies over time. An institution shall also assess the model risk.

11. An institution shall demonstrate to the satisfaction of the competent authorities that its internal estimates of alpha capture in the numerator material sources of dependency of distribution of market values of transactions or of portfolios of transactions across counterparties. Internal estimates of alpha shall take account of the granularity of portfolios.

12. In supervising the use of estimates under paragraph 9, competent authorities shall have regard to the significant variation in estimates of alpha that arises from the potential for mis-specification in the models used for the numerator, especially where convexity is present.

13. Where appropriate, volatilities and correlations of market risk factors used in the joint modelling of market and credit risk shall be conditioned on the credit risk factor to reflect potential increases in volatility or correlation in an economic downturn.
