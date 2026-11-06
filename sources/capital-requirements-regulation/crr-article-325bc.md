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
article: "325bc"
article_title: "Partial expected shortfall calculations"
description: "CRR Article 325bc: Partial expected shortfall calculations"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1b", "section-2"]
amended_by: ["C7", "M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "530-533"
timestamp: 2026-11-06
---

# Article 325bc - Partial expected shortfall calculations

1. Institutions shall calculate all the partial expected shortfall measures referred to in Article 325bb(1) as follows:

(a) daily calculations of the partial expected shortfall measures;

(b) at 97,5th percentile, one tailed confidence interval;

(c) for a given portfolio of trading book positions and non-trading book positions that are subject to foreign exchange or commodity risk, institutions shall calculate the partial expected shortfall measure at time ‘t’ in accordance with the following formula:

$$
PES_{t} = \sqrt{ \left(PES_{t}(T)\right)^{2} + \sum_{j \geq 2} \left( PES_{t}(T, j) \cdot \sqrt{\frac{(LH_{j} - LH_{j-1})}{10}} \right)^{2} }
$$

where:

$PES_{t}$ = the partial expected shortfall measure at time t;

$j$ = the index that denotes the five liquidity horizons listed in the first column of Table 1;

$LH_{j}$ = the length of liquidity horizons j as expressed in days in Table 1;

$T$ = the base time horizon, where T = 10 days;

$PES_{t} (T)$ = the partial expected shortfall measure that is determined by applying scenarios of future shocks with a 10-day time horizon only to the specific set of modellable risk factors of the positions in the portfolio set out in paragraphs 2, 3 and 4 for each partial expected shortfall measure referred to in Article 325bb(1); and

$PES_{t} (T, j)$ = the partial expected shortfall measure that is determined by applying scenarios of future shocks with a 10-day time horizon only to the specific set of modellable risk factors of the positions in the portfolio set out in paragraphs 2, 3 and 4 for each partial expected shortfall measure referred to in Article 325bb(1) and of which the effective $\text{liquidity}^{j}$ horizon, as determined in accordance with Article 325bd(2), is equal or longer than LH.

Table 1

|Liquidity horizon j|Length of liquidity horizon j<br>(in days)|
|---|---|
|1|10|
|2|20|
|3|40|
|4|60|
|5|120|

2. For the purpose of calculating the partial expected shortfall measures $PES_{t}^{RS}$ and $PES_{t}^{RS,i}$ referred to in Article 325bb(1), in addition to the requirements set out in paragraph 1 of this Article, institutions shall meet the following requirements:

(a) in calculating $PES^{RS}_{t}$, institutions shall only apply scenarios of future shocks to a subset of the modellable risk factors of the positions in the portfolio which has been chosen by the institution, to the satisfaction of the competent authorities, so that the following condition is met with the sum taken over from the preceding 60 business days:

$$
\frac{1}{60} \cdot \sum_{k=0}^{59} \frac{PES_{t-k}^{RC}}{PES_{t-k}^{FC}} \geq 75\,\%
$$

An institution that no longer meets the requirement referred to in the first paragraph of this point shall immediately notify the competent authorities thereof and shall update the subset of the modellable risk factors within two weeks in order to meet that requirement; where, after two weeks, that institution has failed to meet that requirement, the institution shall revert to the approach set out in Chapter 1a to calculate the own funds requirements for market risk for some trading desks, until that institution is able to demonstrate to the competent authority that it is meeting the requirement set out in the first subparagraph of this point;

(b) in calculating $PES_{t}^{RS,i}$, institutions shall only apply scenarios of future shocks to the subset of the modellable risk factors of the positions in the portfolio chosen by the institution for the purposes of point (a) of this paragraph and which have been mapped to the broad risk factor category ‘i’ in accordance with Article 325bd;

(c) the data inputs used to determine the scenarios of future shocks applied to the modellable risk factors referred to in points (a) and (b) shall be calibrated to historical data from a continuous 12- month period of financial stress that shall be identified by the institution in order to maximise the value of $PES^{RS}_{t}$; for the purpose of identifying that stress period, institutions shall use an observation period starting at least from 1 January 2007, to the satisfaction of the competent authorities; and

(d) the data inputs of $PES_{t}^{RS,i}$ shall be calibrated to the 12-month stress period that has been identified by the institution for the purposes of point (c).

3. For the purpose of calculating the partial expected shortfall measures $PES_{t}^{RC}$ and $PES_{t}^{RC,i}$ referred to in Article 325bb(1), institutions shall, in addition to the requirements set out in paragraph 1 of this Article, meet the following requirements:

(a) in calculating $PES^{RC}_{t}$, institutions shall only apply scenarios of future shocks to the subset of the modellable risk factors of the positions in the portfolio referred to in point (a) of paragraph 2;

(b) in calculating $PES_{t}^{RC,i}$, institutions shall only apply scenarios of future shocks to the subset of the modellable risk factors of the positions in the portfolio referred to in point (b) of paragraph 2;

(c) the data inputs used to determine the scenarios of future shocks applied to the modellable risk factors referred to in points (a) and (b) of this paragraph shall be calibrated to historical data referred to in point (c) of paragraph 4; those data shall be updated on at least a monthly basis.

4. For the purpose of calculating the partial expected shortfall measures $PES_{t}^{FC}$ and $PES_{t}^{FC,i}$ referred to in Article 325bb(1), institutions shall, in addition to the requirements set out in paragraph 1 of this Article, meet the following requirements:

(a) in calculating $PES^{FC}_{t}$, institutions shall apply scenarios of future shocks to all the modellable risk factors of the positions in the portfolio;

(b) in calculating $PES_{t}^{FC,i}$, institutions shall apply scenarios of future shocks to all the modellable risk factors of the positions in the portfolio which have been mapped to the broad risk factor category i in accordance with Article 325bd;

(c) the data inputs used to determine the scenarios of future shocks applied to the modellable risk factors referred to in points (a) and (b) shall be calibrated to historical data from the preceding 12- month period; where there is a significant upsurge in the price volatility of a material number of modellable risks factors of an institution's portfolio which are not in the subset of the risk factors referred to in point (a) of paragraph 2, competent authorities may require an institution to use historical data for a period shorter than the preceding 12-months, but such a shorter period shall not be shorter than the preceding six-months; competent authorities shall notify EBA of any decision to require an institution to use historical data from a shorter period than 12 months and shall substantiate that decision.

5. In calculating a given partial expected shortfall measure as referred to in Article 325bb(1), institutions shall maintain the values of the modellable risks factors for which they have not been required to apply scenarios of future shocks for that partial expected shortfall measure under paragraphs 2, 3 and 4 of this Article.

6. EBA shall develop draft regulatory technical standards to specify the criteria for the use of data inputs in the risk-measurement model referred to in this Article, including criteria on data accuracy and criteria on the calibration of the data inputs where market data are insufficient.

EBA shall submit those draft regulatory technical standards to the Commission by 10 January 2026.

Power is delegated to the Commission to supplement this Regulation by adopting the regulatory technical standards referred to in the first subparagraph of this paragraph in accordance with Articles 10 to 14 of Regulation (EU) No 1093/2010.
