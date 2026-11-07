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
section: "Section 5"
section_name: "Own funds requirements for the default risk"
sub_section: "Sub-section 1"
sub_section_name: "Own funds requirements for the default risk for non-securitisations"
article: "325y"
article_title: "Calculation of the own funds requirements for the default risk"
description: "CRR Article 325y: Calculation of the own funds requirements for the default risk"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-5", "sub-section-1"]
amended_by: ["M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "503-504"
timestamp: 2026-11-06
---

# Article 325y - Calculation of the own funds requirements for the default risk

1. Net JTD amounts, irrespective of the type of counterparty, shall be multiplied by the default risk weights that correspond to their credit quality, as specified in Table 2:

Table 2

|Credit quality category|Default risk weight|
|---|---|
|Credit quality step 1|0,5 %|
|Credit quality step 2|3 %|
|Credit quality step 3|6 %|
|Credit quality step 4|15 %|
|Credit quality step 5|30 %|
|Credit quality step 6|50 %|
|Unrated|15 %|
|Defaulted|100 %|

2. Exposures which would receive a 0 % risk-weight under the Standardised Approach for credit risk in accordance with Chapter 2 of Title II shall receive a 0 % default risk weight for the own funds requirements for the default risk.

3. The weighted net JTD shall be allocated to the following buckets: corporates, sovereigns, and local governments/municipalities.

4. Weighted net JTD amounts shall be aggregated within each bucket, in accordance with the following formula:

$$
DRC_{b} = \max\left\{ \left(\sum_{i \in long} RW_{i} \cdot net\ JTD_{i}\right) - WtS \cdot \left(\sum_{i \in short} RW_{i} \cdot \left|net\ JTD_{i}\right|\right);\ 0 \right\}
$$

where:

$DRC_{b}$ = the own funds requirement for the default risk for bucket b;

$i$ = the index that denotes an instrument belonging to bucket b;

$RW_{i}$ = the risk weight; and

$WtS$ = a ratio recognising a benefit for hedging relationships within a bucket, which shall be calculated as follows:

$$
WtS = \frac{\sum netJTD_{long}}{\sum netJTD_{long} + \sum \left|netJTD_{short}\right|}
$$

For the purposes of calculating the $DRC_{b}$ and the WtS, the long positions and short positions shall be aggregated for all positions within a bucket, regardless of the credit quality step to which those positions are allocated, to produce the bucket-specific own funds requirements for the default risk.

5. The final own funds requirement for the default risk for non-securitisations shall be calculated as the simple sum of the bucket-level own funds requirements.

6. For the purposes of this Article, an exposure shall be assigned the credit quality category corresponding to the credit quality category that it would be assigned under the standardised approach for credit risk set out in Title II, Chapter 2.
