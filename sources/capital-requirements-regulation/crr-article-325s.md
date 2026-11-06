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
section: "Section 3"
section_name: "Risk factor and sensitivity definitions"
sub_section: "Sub-section 2"
sub_section_name: "Sensitivity definitions"
article: "325s"
article_title: "Vega risk sensitivities"
description: "CRR Article 325s: Vega risk sensitivities"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-3", "sub-section-2"]
amended_by: ["M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "494-494"
timestamp: 2026-11-06
---

# Article 325s - Vega risk sensitivities

1. Institutions shall calculate the vega risk sensitivity of an option to a given risk factor k as follows:

$$
s_{k} = \frac{V_{i}(1{,}01 \cdot vol_{k}, x, y) - V_{i}(vol_{k}, x, y)}{0{,}01}
$$

where:

$s_{k}$ = the vega risk sensitivity of an option;

$k$ = a specific vega risk factor, consisting of an implied volatility;

$\text{vol}_{k}$ = the value of that risk factor, which should be expressed as a percentage; and

$x, y$ = risk factors other than $\text{vol}_{k}$ in the pricing function $V_{i}$.

2. In the case of risk classes where vega risk factors have a maturity dimension, but where the rules to map the risk factors are not applicable because the options do not have a maturity, institutions shall map those risk factors to the longest prescribed maturity. Those options shall be subject to the residual risks add-on.

3. In the case of options that do not have a strike or barrier and options that have multiple strikes or barriers, institutions shall apply the mapping to strikes and maturity used internally by the institution to price the option. Those options shall also be subject to the residual risks add-on.

4. Institutions shall not calculate the vega risk for securitisation tranches included in the ACTP, as referred to in Article 325(6), (7) and (8), that do not have an implied volatility. Own funds requirements for delta and curvature risk shall be computed for those securitisation tranches.
