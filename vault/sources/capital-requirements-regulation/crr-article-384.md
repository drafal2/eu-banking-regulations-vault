---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE VI"
title_name: "OWN FUNDS REQUIREMENTS FOR CREDIT VALUATION ADJUSTMENT RISK"
article: "384"
article_title: "Basic approach"
description: "CRR Article 384: Basic approach"
tags: ["crr", "article", "part-three", "title-vi"]
amended_by: ["M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "611-615"
timestamp: 2026-11-06
---

# Article 384 - Basic approach

1. An institution shall calculate the own funds requirements for CVA risk in accordance with paragraph 2 or 3 of this Article, as applicable, for a portfolio of transactions with one or more counterparties by using one of the following formulae, as appropriate:

(a) the formula set out in paragraph 2 of this Article, where the institution includes in the calculation one or more eligible hedges recognised in accordance with Article 386;

(b) the formula set out in paragraph 3 of this Article, where the institution does not include in the calculation any eligible hedges recognised in accordance with Article 386.

The approaches set out in the first subparagraph, points (a) and (b), shall not be used in combination.

2. An institution that meets the condition referred to in paragraph 1, point (a), shall calculate the own funds requirements for CVA risk as follows:

$$
BACVA^{\text{total}} = \beta \cdot BACVA^{csr - \text{unhedged}} + DS_{CVA} \cdot ( 1 - \beta ) \cdot BACVA^{csr - \text{hedged}}
$$

where:

$BACVA^{\text{total}}$ = the own funds requirements for CVA risk under the basic approach;

$BACVA^{csr - \text{unhedged}}$ = the own funds requirements for CVA risk under the basic approach as calculated in accordance with paragraph 3 for an institution that meets the condition set out in paragraph 1, point (b);

$$
DS_{CVA} = 0{,}65 ;
$$

$\beta = 0{,}25$;

$$
BACVA^{csr-hedged} = \sqrt{ \left( \rho \cdot \sum_{c} (SCVA_{c} - SNH_{c}) - IH \right)^{2} + (1 - \rho^{2}) \cdot \sum_{c} (SCVA_{c} - SNH_{c})^{2} + \sum_{c} HMA_{c} }
$$

where:

$$
SCVA_{c} = \frac{1}{\alpha} \cdot RW_{c} \cdot \sum_{NS \in c} M_{NS}^{c} \cdot EAD_{NS}^{c} \cdot DF_{NS}^{c}
$$

$$
SNH_{c} = \sum_{h \in c} r_{hc} \cdot RW_{h}^{SN} \cdot M_{h}^{SN} \cdot B_{h}^{SN} \cdot DF_{h}^{SN}
$$

$$
IH = \sum_{i} RW_{i}^{ind} \cdot M_{i}^{ind} \cdot B_{i}^{ind} \cdot DF_{i}^{ind}
$$

$$
HMA_{c} = \sum_{h} (1 - r_{hc}^{2}) \cdot \left( RW_{h} \cdot M_{h}^{SN} \cdot B_{h}^{SN} \cdot DF_{h}^{SN} \right)^{2}
$$

$\alpha = 1{,}4$;

$\rho = 0{,}5$;

$c$ = the index that denotes all counterparties for which the institution calculates the own funds requirements for CVA risk using the approach laid down in this Article;

$NS$ = the index that denotes all netting sets with a given counterparty for which the institution calculates the own funds requirements for CVA risk using the approach laid down in this Article;

$h$ = the index that denotes all single-name instruments recognised as eligible hedges in accordance with Article 386 for a given counterparty for which the institution calculates the own funds requirements for CVA risk using the approach laid down in this Article;

$I$ = the index that denotes all index instruments recognised as eligible hedges in accordance with Article 386 for all counterparties for which the institution calculates the own funds requirements for CVA risk using the approach laid down in this Article;

$RW_{c}$ = the risk weight applicable to counterparty c; counterparty c shall be mapped to one of the risk weights based on a combination of sector and credit quality and determined in accordance with Table 1.

Where there are no external ratings for a specific counterparty, institutions may, subject to approval by the competent authorities, map the internal rating to a corresponding external rating and assign a risk weight corresponding to either credit quality step 1 to 3 or credit quality step 4 to 6; otherwise, the risk weights for unrated exposures shall be applied.

$M_{NS}^{c}$ = = the effective maturity for the netting set NS with counterparty c;

$M_{NS}^{c}$ shall be calculated in accordance with Article 162; however, for that calculation, $M_{NS}^{c}$ shall not be capped at five years, but at the longest contractual remaining maturity in the netting set;

$EAD_{NS}^{c}$ = the counterparty credit risk exposure value of the netting set NS with counterparty c, including the effect of collateral in accordance with the methods set out in Title II, Chapter 6, Sections 3 to 6, as applicable to the calculation of the own funds requirements for counterparty credit risk referred to in Article 92(4), points (a) and (g);

$DF_{NS}^{c}$ = the supervisory discount factor for the netting set NS with counterparty c.

For an institution, using the methods set out in Title II, Chapter 6, Section 6, the supervisory discount factor shall be set at 1; in all other cases, the supervisory discount factor shall be calculated as follows:

$\frac{1 - e^{-0{,}05 \cdot M_{NS}^{c}}}{0{,}05 \cdot M_{NS}^{c}}$

$r_{hc}$ = the supervisory correlation factor between the credit spread risk of counterparty c and the credit spread risk of a single-name instrument recognised as an eligible hedge h for counterparty c, determined in accordance with Table 2;

$M_{h}^{SN}$ = the residual maturity of a single-name instrument recognised as an eligible hedge;

$B_{h}^{SN}$ = the notional of a single name instrument recognised as an eligible hedge;

$DF_{h}^{SN}$ = the supervisory discount factor for a single name instrument recognised as an eligible hedge, calculated as follows: $\frac{1 - e^{-0{,}05 \cdot M_{h}^{SN}}}{0{,}05 \cdot M_{h}^{SN}}$

$RW_{h}^{SN}$ = the supervisory risk weight of a single-name instrument recognised as an eligible hedge; those risk weights shall be based on a combination of sector and credit quality of the reference credit spread of the hedging instrument and determined in accordance with Table 1;

$M_{i}^{ind}$ = the residual maturity of one or more positions in the same index instrument recognised as an eligible hedge; in the case of more than one position in the same index instrument, $M_{i}^{ind}$ shall be the notional-weighted maturity of all those

$B_{i}^{ind}$ = the full notional of one or more positions in the same index instrument recognised as an eligible hedge;

$DF_{i}^{ind}$ = the supervisory discount factor for one or more positions in the same index instrument recognised as an eligible hedge, calculated as follows:

$\frac{1 - e^{-0{,}05 \cdot M_{i}^{ind}}}{0{,}05 \cdot M_{i}^{ind}}$

$RW_{i}^{ind}$ = the supervisory risk weight of an index instrument recognised as an eligible hedge; $RW_{i}^{ind}$ shall be based on a combination of sector and credit quality of all index constituents, calculated as follows:

(a) where all index constituents belong to the same sector and have the same credit quality, as determined in accordance with Table 1, $RW_{i}^{ind}$ shall be calculated as the relevant risk weight of Table 1 for that sector and credit quality multiplied by 0,7;

(b) where all index constituents do not belong to the same sector or do not have the same credit quality, $RW_{i}^{ind}$ shall be calculated as a weighted average of the risk weights of all index constituents, as determined in accordance with Table 1, multiplied by 0,7;

Table 1

|Sector of counterparty|Credit quality|Col3|
|---|---|---|
|Sector of counterparty|Credit quality<br>step 1 to 3|Credit quality step 4 to<br>6 and not rated|
|Central government, including central banks, multilateral development<br>banks and international organisations referred to in Article 117(2) or<br>Article 118|0,5 %|2,0 %|
|Regional government or local authority and public sector entities|1,0 %|4,0 %|
|Financial sector entities, including credit institutions incorporated or established by a central government, a regional government or a local authority,<br>and promotional lenders|5,0 %|12,0 %|
|Basic materials, energy, industrials, agriculture, manufacturing, mining and<br>quarrying|3,0 %|7,0 %|
|Consumer goods and services, transportation and storage, administrative<br>and support service activities|3,0 %|8,5 %|
|Technology, telecommunications|2,0 %|5,5 %|
|Health care, utilities, professional and technical activities|1,5 %|5,0 %|
|Other sector|5,0 %|12,0 %|

Table 2

Correlations between credit spread of counterparty and single-name hedge

|Correlations between credit spread of counterparty and single-name hedge|Col2|
|---|---|
|Single-name hedge h of counterparty i|Value of r hc|
|Counterparties referred to in Article 386(3), point (a)(i)|100 %|
|Counterparties referred to in Article 386(3), point (a)(ii)|80 %|
|Counterparties referred to in Article 386(3), point (a)(iii)|50 %|

3. An institution that meets the condition referred to in paragraph 1, point (b), shall calculate the own funds requirements for CVA risk as follows:

$$
BACVA^{csr-unhedged} = DS_{CVA} \cdot \sqrt{ \left( \rho \cdot \sum_{c} SCVA_{c} \right)^{2} + (1 - \rho^{2}) \cdot \sum_{c} SCVA_{c}^{2} }
$$

where all of the terms are the ones set out in paragraph 2.
