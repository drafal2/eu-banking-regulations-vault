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
sub_section: "Sub-section 3"
sub_section_name: "Own funds requirements for the default risk for securitisations included in the ACTP"
article: "325ad"
article_title: "Calculation of the own funds requirements for the default risk for the ACTP"
description: "CRR Article 325ad: Calculation of the own funds requirements for the default risk for the ACTP"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-5", "sub-section-3"]
amended_by: ["C7", "M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "508-508"
timestamp: 2026-11-06
---

# Article 325ad - Calculation of the own funds requirements for the default risk for the ACTP

1. Net JTD amounts shall be multiplied by:

(a) for non-tranched products, the default risk weights corresponding to their credit quality as specified in Article 325y(1) and (2);

(b) for tranched products, the default risk weights referred to in Article 325aa(1).

2. Risk-weighted net JTD amounts shall be assigned to buckets that correspond to an index.

3. Weighted net JTD amounts shall be aggregated within each bucket in accordance with the following formula:

$$
DRC_{b} = \sum_{i \in long} RW_{i} \cdot netJTD_{i} - WtS_{ACTP} \cdot \left( \sum_{i \in short} RW_{i} \cdot \left|netJTD_{i}\right| \right)
$$

where:

$DRC_{b}$ = the own funds requirement for the default risk for bucket b;

$i$ = an instrument belonging to bucket b; and

$WtS_{ACTP}$ = the ratio recognising a benefit for hedging relationships within a bucket, which shall be calculated in accordance with the WtS formula set out in Article 325y(4), but using long positions and short positions across the entire ACTP and not just the positions in the particular bucket.

4. Institutions shall calculate the own funds requirements for the default risk for the ACTP by using the following formula:

$$
DRC_{ACTP} = \max\left\{ \sum_{b} \left( \max\{DRC_{b}, 0\} + 0{,}5 \cdot \min\{DRC_{b}, 0\} \right);\ 0 \right\}
$$

where:

$DRC_{ACTP}$ = the own funds requirement for the default risk for the ACTP; and

$DRC_{b}$ = the own funds requirement for the default risk for bucket b.
