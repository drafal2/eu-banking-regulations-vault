---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE IV"
title_name: "OWN FUNDS REQUIREMENTS FOR MARKET RISK"
chapter: "CHAPTER 1b"
chapter_name: "Alternative internal model approach"
section: "Section 2"
section_name: "General requirements"
article: "325bb"
article_title: "Expected shortfall risk measure"
description: "CRR Article 325bb: Expected shortfall risk measure"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1b", "section-2"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "529-530"
timestamp: 2026-11-06
---

# Article 325bb - Expected shortfall risk measure

1. Institutions shall calculate the expected shortfall risk measure referred to in point (a) of Article 325ba(1) for any given date ‘t’ and for any given portfolio of trading book positions and non-trading book positions that are subject to foreign exchange or commodity risk as follows:

$$
ES_{t} = \rho \cdot (UES_{t}) + (1 - \rho) \cdot \sum_{i} UES_{t}^{i}
$$

where:

$ES_{t}$ = the expected shortfall risk measure;

$i$ = the index that denotes the five broad categories of risk factors listed in the first column of Table 2 of Article 325bd;

$UES_{t}$ = the unconstrained expected shortfall measure calculated as follows:

$$
UES_{t} = PES_{t}^{RS} \cdot \max\left( \frac{PES_{t}^{FC}}{PES_{t}^{RC}},\ 1 \right)
$$

$UES_{t}^{i}$ = the unconstrained expected shortfall measure for broad risk factor category i and calculated as follows:

$$
UES_{t}^{i} = PES_{t}^{RS,i} \cdot \max\left( \frac{PES_{t}^{FC,i}}{PES_{t}^{RC,i}},\ 1 \right)
$$

$\rho$ = the supervisory correlation factor across broad categories of risk; $\rho$ = 50 %;

$PES_{t}^{RS}$ = the partial expected shortfall measure that shall be calculated for all the positions in the portfolio in accordance with Article 325bc(2);

$PES_{t}^{RC}$ = the partial expected shortfall measure that shall be calculated for all the positions in the portfolio in accordance with Article 325bc(3);

$PES_{t}^{FC}$ = the partial expected shortfall measure that shall be calculated for all the positions in the portfolio in accordance with Article 325bc(4);

$PES_{t}^{RS, i}$ = the partial expected shortfall measure for broad risk factor category i that shall be calculated for all the positions in the portfolio in accordance with Article 325bc(2);

$PES_{t}^{RC, i}$ = the partial expected shortfall measure for broad risk factor category i that shall be calculated for all the positions in the portfolio in accordance with Article 325bc(3); and

$PES_{t}^{FC, i}$ = the partial expected shortfall measure for broad risk factor category i that shall be calculated for all the positions in the portfolio in accordance with of Article 325bc(4).

2. Institutions shall only apply scenarios of future shocks to the specific set of modellable risk factors applicable to each partial expected shortfall measure, as set out in Article 325bc, when determining each partial expected shortfall measure for the calculation of the expected shortfall risk measure in accordance with paragraph 1.

3. Where at least one transaction of the portfolio has at least one modellable risk factor which has been mapped to the broad risk factor category i in accordance with Article 325bd, institutions shall calculate the unconstrained expected shortfall measure for the broad risk factor category i and include it in the formula for the expected shortfall risk measure referred to in paragraph 1 of this Article.

4. By way of derogation from paragraph 1, an institution may reduce the frequency of the calculation of the unconstrained expected shortfall measures $UES_{t}^{i}$ and of the partial expected shortfall measures $PES_{t}^{RS,i}$, $PES_{t}^{RC,i}$ and $PES_{t}^{FC,i}$ for all broad risk factor categories i from daily to weekly, provided that both of the following conditions are met:

(a) the institution is able to demonstrate to its competent authority that calculating the unconstrained expected shortfall measure $UES^{i}_{t}$ does not underestimate the market risk of the relevant trading book positions;

(b) the institution is able to increase the frequency of calculation of $UES_{t}^{i}$, $PES_{t}^{RS,i}$, $PES_{t}^{RC,i}$ and $PES_{t}^{FC,i}$ from weekly to daily where required by its competent authority.
