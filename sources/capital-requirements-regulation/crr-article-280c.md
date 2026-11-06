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
article: "280c"
article_title: "Credit risk category add-on"
description: "CRR Article 280c: Credit risk category add-on"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "405-408"
timestamp: 2026-11-06
---

# Article 280c - Credit risk category add-on

1. For the purposes of paragraph 2, institutions shall establish the relevant credit reference entities of the netting set in accordance with the following:

(a) there shall be one credit reference entity for each issuer of a reference debt instrument that underlies a single-name transaction allocated to the credit risk category; single-name transactions shall be assigned to the same credit reference entity only where the underlying reference debt instrument of those transactions is issued by the same issuer;

(b) there shall be one credit reference entity for each group of reference debt instruments or single-name credit derivatives that underlie a multi-name transaction allocated to the credit risk category; multi-names transactions shall be assigned to the same credit reference entity only where the group of underlying reference debt instruments or single-name credit derivatives of those transactions have the same constituents.

2. For the purposes of Article 278, institution shall calculate the credit risk category add-on for a given netting set as follows:

$$
AddOn^{Credit} = \sum_{j} AddOn_{j}^{Credit}
$$

where:

$AddOn^{\text{Credit}}$ = credit risk category add-on;

$j$ = the index that denotes all the credit risk hedging sets established in accordance with point (c) of Article 277a(1) and with Article 277a(2) for the netting set; and

$AddOn^{\text{Credit}}_{j}$ = the credit risk category add-on for hedging set j calculated in accordance with paragraph 3.

3. Institutions shall calculate the credit risk category add-on for hedging set j as follows:

$$
AddOn_{j}^{Credit} = \epsilon_{j} \sqrt{ \left( \sum_{k} \rho_{k}^{Credit} \cdot AddOn(Entity_{k}) \right)^{2} + \sum_{k} \left( 1 - \left(\rho_{k}^{Credit}\right)^{2} \right) \cdot \left( AddOn(Entity_{k}) \right)^{2} }
$$

where:

$AddOn^{\text{Credit}}_{j}$ = the credit risk category add-on for hedging set j;

$\epsilon_{j}$ = the hedging set supervisory factor coefficient of hedging set j determined in accordance with Article 280;

$k$ = the index that denotes the credit reference entities of the netting set established in accordance with paragraph 1;

$\rho^{\text{Credit}}_{k}$ = the correlation factor of the credit reference entity k; where the credit reference entity k has been established in accordance with point (a) of paragraph 1, $\rho_{k}^{Credit} = 50\,\%$, where the credit reference entity k has been established in accordance with point (b) of paragraph 1, $\rho_{k}^{Credit} = 80\,\%$; and $AddOn (\text{Entity}_{k})$ = the add-on for the credit reference entity k determined in accordance with paragraph 4.

4. Institutions shall calculate the add-on for the credit reference entity k as follows:

$$
AddOn(Entity_{k}) = EffNot_{k}^{Credit}
$$

where:

$EffNot^{\text{Credit}}_{k}$ = the effective notional amount of the credit reference entity k calculated as follows:

$$
EffNot_{k}^{Credit} = \sum_{l \in \text{Credit reference entity } k} SF_{k,l}^{Credit} \cdot RiskPosition_{l}
$$

where:

$l$ = the index that denotes the risk position; and $SF_{k,l}^{Credit}$ = the supervisory factor applicable to the credit reference entity k calculated in accordance with paragraph 5.

5. Institutions shall calculate the supervisory factor applicable to the credit reference entity k as follows:

(a) for the credit reference entity k established in accordance with point (a) of paragraph 1, $SF_{k,l}^{Credit}$ shall be mapped to one of the six supervisory factors set out in Table 3 of this paragraph on the basis of an external credit assessment by a nominated ECAI of the corresponding individual issuer; for an individual issuer for which a credit assessment by a nominated ECAI is not available:

(i) an institution using the approach referred to in Chapter 3 shall map the internal rating of the individual issuer to one of the external credit assessments;

(ii) an institution using the approach referred to in Chapter 2 shall assign $SF_{k,l}^{Credit} = 0{,}54\,\%$ to that credit reference entity; however, where an institution applies Article 128 to risk weight counterparty credit risk exposures to that individual issuer, $SF_{k,l}^{Credit} = 1{,}6\,\%$ shall be assigned to that credit reference entity;

(b) for the credit reference entity k established in accordance with point (b) of paragraph 1:

(i) where a risk position l assigned to the credit reference entity k is a credit index listed on a recognised exchange, $SF_{k,l}^{Credit}$ shall be mapped to one of the two supervisory factors set out in Table 4 of this paragraph on the basis of the credit quality of the majority of its individual constituents;

(ii) where a risk position l assigned to the credit reference entity k is not referred to in point (i) of this point, $SF_{k,l}^{Credit}$ shall be the weighted average of the supervisory factors mapped to each constituent in accordance with the method set out in point (a), where the weights are defined by the proportion of notional of the constituents in that position.

Table 3

|Credit quality step|Supervisory factor for single-name transactions|
|---|---|
|1|0,38 %|
|2|0,42 %|
|3|0,54 %|
|4|1,06 %|
|5|1,6 %|
|6|6,0 %|

Table 4

|Dominant credit quality|Supervisory factor for quoted indices|
|---|---|
|Investment grade|0,38 %|
|Non-investment grade|1,06 %|
