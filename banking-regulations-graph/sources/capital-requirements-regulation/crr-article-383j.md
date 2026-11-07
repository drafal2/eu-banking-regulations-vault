---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE VI"
title_name: "OWN FUNDS REQUIREMENTS FOR CREDIT VALUATION ADJUSTMENT RISK"
article: "383j"
article_title: "Vega risk sensitivities"
description: "CRR Article 383j: Vega risk sensitivities"
tags: ["crr", "article", "part-three", "title-vi"]
amended_by: ["M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "599-600"
timestamp: 2026-11-06
---

# Article 383j - Vega risk sensitivities

Institutions shall calculate the vega risk sensitivities of the aggregate CVA to risk factors consisting of implied volatility, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{vol_{k}}^{CVA} = \frac{V_{CVA}(vol_{k} \cdot 1{,}01, x, y \ldots) - V_{CVA}(vol_{k}, x, y \ldots)}{0{,}01}
$$

$$
S_{vol_{k}}^{hedge_{i}} = \frac{V_{i}(vol_{k} \cdot 1{,}01, w, z \ldots) - V_{i}(vol_{k}, w, z \ldots)}{0{,}01}
$$

where:

$S_{vol_{k}}^{CVA}$ = the sensitivities of the aggregate CVA to an implied volatility risk factor;

$\text{vol}_{k}$ = the value of the implied volatility risk factor;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $\text{vol}_{k}$ in the pricing function $V_{CVA}$;

$S_{vol_{k}}^{hedge_{i}}$ = the sensitivities of the eligible hedge instrument i to an implied volatility risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $\text{vol}_{k}$ in the pricing function $V_{i}$.
