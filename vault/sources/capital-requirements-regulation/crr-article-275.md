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
article: "275"
article_title: "Replacement cost"
description: "CRR Article 275: Replacement cost"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "390-391"
timestamp: 2026-11-06
---

# Article 275 - Replacement cost

1. Institutions shall calculate the replacement cost RC for netting sets that are not subject to a margin agreement, in accordance with the following formula:

$RC = \max \{ CMV - NICA, 0 \}$

2. Institutions shall calculate the replacement cost for single netting sets that are subject to a margin agreement in accordance with the following formula:

$RC = \max \{ CMV - VM - NICA, TH + MTA - NICA, 0 \}$

where:

$RC$ = the replacement cost;

$VM$ = the volatility-adjusted value of the net variation margin received or posted, as applicable, to the netting set on a regular basis to mitigate changes in the netting set's CMV;

$TH$ = the margin threshold applicable to the netting set under the margin agreement below which the institution cannot call for collateral; and

$MTA$ = the minimum transfer amount applicable to the netting set under the margin agreement.

3. Institutions shall calculate the replacement cost for multiple netting sets that are subject to the same margin agreement in accordance with the following formula:

$$
RC = \max\left\{ \sum_{i} \max\{CMV_{i},\ 0\} - \max\{VM_{MA} + NICA_{MA},\ 0\},\ 0 \right\} + \max\left\{ \sum_{i} \min\{CMV_{i},\ 0\} - \min\{VM_{MA} + NICA_{MA},\ 0\},\ 0 \right\}
$$

where:

$RC$ = the replacement cost;

$i$ = the index that denotes the netting sets that are subject to the single margin agreement;

$CMV_{i}$ = the CMV of netting set i;

$VM_{MA}$ = the sum of the volatility-adjusted value of collateral received or posted, as applicable, to multiple netting sets on a regular basis to mitigate changes in their CMV; and

$NICA_{MA}$ = the sum of the volatility-adjusted value of collateral received or posted, as applicable, to multiple netting sets other than $VM_{MA}$.

For the purposes of the first subparagraph, $NICA_{MA}$ may be calculated at trade level, at netting set level or at the level of all the netting sets to which the margin agreement applies depending on the level at which the margin agreement applies.
