---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 4"
chapter_name: "Credit risk mitigation"
section: "Section 4"
section_name: "Calculating the effects of credit risk mitigation"
sub_section: "Sub-section 1"
sub_section_name: "Funded credit protection"
article: "223"
article_title: "Financial Collateral Comprehensive Method"
description: "CRR Article 223: Financial Collateral Comprehensive Method"
tags: ["crr", "article", "part-three", "title-ii", "chapter-4", "section-4", "sub-section-1"]
amended_by: ["C2", "M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "316-318"
timestamp: 2026-11-06
---

# Article 223 - Financial Collateral Comprehensive Method

1. In order to take account of price volatility, institutions shall apply volatility adjustments to the market value of collateral, as set out in Articles 224 to 227, when valuing financial collateral for the purposes of the Financial Collateral Comprehensive Method.

Where collateral is denominated in a currency that differs from the currency in which the underlying exposure is denominated, institutions shall add an adjustment reflecting currency volatility to the volatility adjustment appropriate to the collateral as set out in Articles 224 to 227.

In the case of OTC derivatives transactions covered by netting agreements recognised by the competent authorities under Chapter 6, institutions shall apply a volatility adjustment reflecting currency volatility when there is a mismatch between the collateral currency and the settlement currency. Even where multiple currencies are involved in the transactions covered by the netting agreement, institutions shall apply a single volatility adjustment.

2. Institutions shall calculate the volatility-adjusted value of the collateral ($C_{VA}$) they need to take into account as follows:

$$
C_{VA} = C \cdot \left(1 - H_{C} - H_{fx}\right)
$$

where:

$C$ = the value of the collateral;

$H_{C}$ = the volatility adjustment appropriate to the collateral, as calculated under Articles 224 and 227;

$H_{fx}$ = the volatility adjustment appropriate to currency mismatch, as calculated under Articles 224 and 227.

Institutions shall use the formula in this paragraph when calculating the volatility-adjusted value of the collateral for all transactions except for those transactions subject to recognised master netting agreements to which the provisions set out in Articles 220 and 221 apply.

3. Institutions shall calculate the volatility-adjusted value of the exposure ($E_{VA}$) they need to take into account as follows:

$$
E_{VA} = E \cdot \left(1 + H_{E}\right)
$$

where:

$E$ = the exposure value as would be determined under Chapter 2 or Chapter 3, as applicable, where the exposure was not collateralised;

$H_{E}$ = the volatility adjustment appropriate to the exposure, as calculated under Articles 224 and 227.

In the case of OTC derivative transactions, institutions using the method laid down in Section 6 of Chapter 6 shall calculate $E_{VA}$ as follows:

$$
E_{VA} = E .
$$

4. For the purpose of calculating E in paragraph 3, the following shall apply:

(a) for institutions calculating risk-weighted exposure amounts under the Standardised Approach, the exposure value of an off-balance-sheet item listed in Annex I shall be 100 % of that item’s value rather than the exposure value indicated in Article 111(2);

(b) for off-balance-sheet items other than derivatives treated under the IRB Approach, institutions shall calculate their exposure values using a CCF of 100 % instead of the SA-CCF or IRB-CCF provided for in Article 166(8), (8a) and (8b).

5. Institutions shall calculate the fully adjusted value of the exposure (E*), taking into account both volatility and the risk-mitigating effects of collateral as follows:

$$
E^{*} = \max\left\{0,\ E_{VA} - C_{VAM}\right\}
$$

where:

$E_{VA}$ = the volatility adjusted value of the exposure as calculated in paragraph 3;

$C_{VAM}$ = $C_{VA}$ further adjusted for any maturity mismatch in accordance with the provisions of Section 5;

In the case of OTC derivative transactions, institutions using the methods laid down in Sections 3, 4 and 5 of Chapter 6 shall take into account the risk-mitigating effects of collateral in accordance with the provisions laid down in Sections 3, 4 and 5 of Chapter 6, as applicable.

6. Institutions shall calculate volatility adjustments by using the Supervisory Volatility Adjustments Approach referred to in Articles 224 to 227.

7. Where the collateral consists of a number of eligible items, institutions shall calculate the volatility adjustment (H) as follows:

$$
H = \sum_{i} a_{i} H_{i}
$$

where:

$a_{i}$ = the proportion of the value of an eligible item i in the total value of collateral;

$H_{i}$ = the volatility adjustment applicable to eligible item i.
