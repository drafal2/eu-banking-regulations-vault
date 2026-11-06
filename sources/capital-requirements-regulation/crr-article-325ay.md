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
section: "Section 6"
section_name: "Risk weights and correlations"
sub_section: "Sub-section 2"
sub_section_name: "Vega and curvature risk weights and correlations"
article: "325ay"
article_title: "Vega and curvature risk correlations"
description: "CRR Article 325ay: Vega and curvature risk correlations"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-6", "sub-section-2"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "523-524"
timestamp: 2026-11-06
---

# Article 325ay - Vega and curvature risk correlations

1. Between vega risk sensitivities within the same bucket of the general interest rate risk (GIRR) class, the correlation parameter $\rho_{kl}$ shall be set as follows:.

$$
\rho_{kl} = \min\left\{ \rho_{kl}^{(\text{option maturity})} \cdot \rho_{kl}^{(\text{underlying maturity})};\ 1 \right\}
$$

where:

$\rho_{kl}^{(\text{option maturity})}$ shall be equal to $e^{-\alpha \cdot \frac{|T_{k} - T_{l}|}{\min\{T_{k};\ T_{l}\}}}$ where $\alpha$ shall be set at 1 %, $T_{k}$ and $T_{l}$ shall be equal to the maturities of the options for which the vega sensitivities are derived, expressed as a number of years; and $\rho_{kl}^{(\text{underlying maturity})}$ is equal to $e^{-\alpha \cdot \frac{|T_{k}^{U} - T_{l}^{U}|}{\min\{T_{k}^{U};\ T_{l}^{U}\}}}$, where $\alpha$ is set at 1 %, $T_{k}^{U}$ and $T_{l}^{U}$ shall be equal to the maturities of the underlyings of the options for which the vega sensitivities are derived, minus the maturities of the corresponding options, expressed in both cases as a number of years.

2. Between vega risk sensitivities within a bucket of the other risk classes, the correlation parameter $\rho_{kl}$ shall be set as follows:

$$
\rho_{kl} = \min\left\{ \rho_{kl}^{(DELTA)} \cdot \rho_{kl}^{(\text{option maturity})};\ 1 \right\}
$$

where:

$\rho_{kl}^{(DELTA)}$ shall be equal to the delta intra-bucket correlation corresponding to the bucket to which vega risk factors k and l would be allocated; and

$\rho_{kl}^{(\text{option maturity})}$ shall be set in accordance with paragraph 1.

3. With regard to vega risk sensitivities between buckets within a risk class (GIRR and non-GIRR), the same correlation parameters for $\gamma_{bc}$, as specified for delta correlations for each risk class in Section 4, shall be used in the vega risk context.

4. There shall be no diversification or hedging benefit recognised in the standardised approach between vega risk factors and delta risk factors. Vega risk charges and delta risk charges shall be aggregated by simple summation.

5. The curvature risk correlations shall be the square of corresponding delta risk correlations $\rho_{kl}$ and $\gamma_{bc}$ referred to in Subsection 1.
