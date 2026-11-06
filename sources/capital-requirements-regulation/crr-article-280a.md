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
article: "280a"
article_title: "Interest rate risk category add-on"
description: "CRR Article 280a: Interest rate risk category add-on"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "403-404"
timestamp: 2026-11-06
---

# Article 280a - Interest rate risk category add-on

1. For the purposes of Article 278, institutions shall calculate the interest rate risk category add-on for a given netting set as follows:

$$
AddOn^{IR} = \sum_{j} AddOn_{j}^{IR}
$$

where:

$AddOn^{IR}$ = the interest rate risk category add-on;

$j$ = the index that denotes all the interest rate risk hedging sets established in accordance with point (a) of Article 277a(1) and with Article 277a(2) for the netting set; and $AddOn^{IR}_{j}$ = the interest rate risk category add-on for hedging set j calculated in accordance with paragraph 2.

2. Institutions shall calculate the interest rate risk category add-on for hedging set j as follows:

$$
AddOn_{j}^{IR} = \epsilon_{j} \cdot SF^{IR} \cdot EffNot_{j}^{IR}
$$

where:

$\epsilon_{j}$ = the hedging set supervisory factor coefficient of hedging set j determined in accordance with the applicable value specified in Article 280;

$SF^{IR}$ = the supervisory factor for the interest rate risk category with a value equal to 0,5 %; and $EffNot^{IR}_{j}$ = the effective notional amount of hedging set j calculated in accordance with paragraph 3.

3. For the purpose of calculating the effective notional amount of hedging set j, institutions shall first map each transaction of the hedging set to the appropriate bucket in Table 2. They shall do so on the basis of the end date of each transaction as determined under point (a) of Article 279b(1):

Table 2

|Bucket|End date<br>(in years)|
|---|---|
|1|> 0 and <= 1|
|2|> 1 and <= 5|
|3|> 5|

Institutions shall then calculate the effective notional amount of hedging set j in accordance with the following formula:

$$
EffNot_{j}^{IR} = \sqrt{\left[ (D_{j,1})^{2} + (D_{j,2})^{2} + (D_{j,3})^{2} + 1{,}4 \cdot D_{j,1} \cdot D_{j,2} + 1{,}4 \cdot D_{j,2} \cdot D_{j,3} + 0{,}6 \cdot D_{j,1} \cdot D_{j,3} \right]}
$$

where:

$EffNot^{IR}_{j}$ = the effective notional amount of hedging set j; and $D_{j, k}$ = the effective notional amount of bucket k of hedging set j calculated as follows:

$$
D_{j,k} = \sum_{l \in \text{Bucket } k} RiskPosition_{l}
$$

where:

$l$ = the index that denotes the risk position.
