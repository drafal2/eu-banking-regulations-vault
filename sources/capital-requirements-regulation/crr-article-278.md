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
section: "Section 3"
section_name: "Standardised approach for counterparty credit risk"
article: "278"
article_title: "Potential future exposure"
description: "CRR Article 278: Potential future exposure"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "395-396"
timestamp: 2026-11-06
---

# Article 278 - Potential future exposure

1. Institutions shall calculate the potential future exposure of a netting set as follows:

$$
PFE = \text{multiplier} \cdot \sum_{a} AddOn^{(a)}
$$

where:

$PFE$ = the potential future exposure;

$a$ = the index that denotes the risk categories included in the calculation of the potential future exposure of the netting set;

$AddOn^{(a)}$ = the add-on for risk category a calculated in accordance with Articles 280a to 280f, as applicable; and

multiplier = the multiplication factor calculated in accordance with the formula referred to in paragraph 3.

For the purpose of this calculation, institutions shall include the add-on of a given risk category in the calculation of the potential future exposure of a netting set where at least one transaction of the netting set has been mapped to that risk category.

2. The potential future exposure of multiple netting sets that are subject to one margin agreement, as referred in Article 275(3), shall be calculated as the sum of the potential future exposures of all the individual netting sets as if they were not subject to any form of a margin agreement.

3. For the purposes of paragraph 1, the multiplier shall be calculated as follows:

$$
\text{multiplier} = \begin{cases} 1 & \text{if } z \geq 0 \\ \min\left\{1,\ Floor_{m} + (1 - Floor_{m}) \cdot \exp\left(\frac{z}{y}\right)\right\} & \text{if } z < 0 \end{cases}
$$

where:

$$
\text{Floor}_{m} = 5 \% ;
$$

$$
y = 2 \cdot (1 - Floor_{m}) \cdot \sum_{a} AddOn^{(a)}
$$

$$
z = \begin{cases} CMV - NICA & \text{for the netting sets referred to in Article 275(1)} \\ CMV - VM - NICA & \text{for the netting sets referred to in Article 275(2)} \\ CMV_{i} - NICA_{i} & \text{for the netting sets referred to in Article 275(3)} \end{cases}
$$

$NICA_{i}$ = the net independent collateral amount calculated only for transactions that are included in netting set i. $NICA_{i}$ shall be calculated at trade level or at netting set level depending on the margin agreement.
