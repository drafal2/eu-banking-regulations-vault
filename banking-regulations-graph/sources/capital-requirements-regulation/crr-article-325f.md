---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE IV"
title_name: "OWN FUNDS REQUIREMENTS FOR MARKET RISK"
chapter: "CHAPTER 1a"
chapter_name: "Alternative standardised approach"
section: "Section 2"
section_name: "Sensitivities-based method for calculating the own funds requirement"
article: "325f"
article_title: "Own funds requirements for delta and vega risks"
description: "CRR Article 325f: Own funds requirements for delta and vega risks"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-2"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "473-475"
timestamp: 2026-11-11
---

# Article 325f - Own funds requirements for delta and vega risks

1. Institutions shall apply the delta and vega risk factors described in Subsection 1 of Section 3 to calculate the own funds requirements for delta and vega risks.

2. Institutions shall apply the process set out in paragraphs 3 to 8 to calculate own funds requirements for delta and vega risks.

3. For each risk class, the sensitivity of all instruments in scope of the own funds requirements for delta or vega risks to each of the applicable delta or vega risk factors included in that risk class shall be calculated by using the corresponding formulas in Subsection 2 of Section 3. If the value of an instrument depends on several risk factors, the sensitivity shall be determined separately for each risk factor.

4. Sensitivities shall be assigned to one of the buckets ‘b’ within each risk class.

5. Within each bucket ‘b’, the positive and negative sensitivities to the same risk factor shall be netted, giving rise to net sensitivities ($s_{k}$) to each risk factor k within a bucket.

6. The net sensitivities to each risk factor within each bucket shall be multiplied by the corresponding risk weights set out in Section 6, giving rise to weighted sensitivities to each risk factor within that bucket in accordance with the following formula:

$$
WS_{k} = RW_{k} \cdot s_{k}
$$

where:

$WS_{k}$ = the weighted sensitivities;

$RW_{k}$ = the risk weights; and

$s_{k}$ = the risk factor.

7. The weighted sensitivities to the different risk factors within each bucket shall be aggregated in accordance with the formula below, where the quantity within the square root function is floored at zero, giving rise to the bucket-specific sensitivity. The corresponding correlations for weighted sensitivities within the same bucket ($\rho_{kl}$), set out in Section 6, shall be used.

$$
K_{b} = \sqrt{ \sum_{k} WS_{k}^{2} + \sum_{k} \sum_{k \neq l} \rho_{kl} WS_{k} WS_{l} }
$$

where:

$K_{b}$ = the bucket-specific sensitivity; and

$WS$ = the weighted sensitivities.

8. The bucket-specific sensitivity shall be calculated for each bucket within a risk class in accordance with paragraphs 5, 6 and 7. Once the bucket-specific sensitivity has been calculated for all buckets, weighted sensitivities to all risk factors across buckets shall be aggregated in accordance with the formula below, using the corresponding correlations $\gamma_{bc}$ for weighted sensitivities in different buckets set out in Section 6, giving rise to the risk-class specific own funds requirement for delta or vega risk:

$$
\text{Risk-class specific own funds requirement for delta or vega risk} = \sqrt{ \sum_{b} K_{b}^{2} + \sum_{b} \sum_{c \neq b} \gamma_{bc} S_{b} S_{c} }
$$

where:

$S_{b}$ = $\sum_{k} WS_{k}$ for all risk factors in bucket b and $S_{c}$ = $\sum_{k} WS_{k}$ in bucket c; where those values for $S_{b}$ and $S_{c}$ produce a negative number for the overall sum of $\sum_{b} K_{b}^{2} + \sum_{b} \sum_{c \neq b} \gamma_{bc} S_{b} S_{c}$,, the institution shall calculate the risk-class specific own funds requirements for delta or vega risk using an alternative specification whereby

$S_{b} = \max\left[\min\left(\sum_{k} WS_{k}, K_{b}\right), -K_{b}\right]$ for all risk factors in bucket b and

$S_{c} = \max\left[\min\left(\sum_{k} WS_{k}, K_{c}\right), -K_{c}\right]$ for all risk factors in bucket c.

The risk-class specific own funds requirements for delta or vega risk shall be calculated for each risk class in accordance with paragraphs 1 to 8.
