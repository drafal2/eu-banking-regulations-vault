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
article: "280d"
article_title: "Equity risk category add-on"
description: "CRR Article 280d: Equity risk category add-on"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "408-410"
timestamp: 2026-11-06
---

# Article 280d - Equity risk category add-on

1. For the purposes of paragraph 2, institutions shall establish the relevant equity reference entities of the netting set in accordance with the following:

(a) there shall be one equity reference entity for each issuer of a reference equity instrument that underlies a single-name transaction allocated to the equity risk category; single-name transactions shall be assigned to the same equity reference entity only where the underlying reference equity instrument of those transactions is issued by the same issuer;

(b) there shall be one equity reference entity for each group of reference equity instruments or single-name equity derivatives that underlie a multi-name transaction allocated to the equity risk category; multi-names transactions shall be assigned to the same equity reference entity only where the group of underlying reference equity instruments or single-name equity derivatives of those transactions, as applicable, has the same constituents.

2. For the purposes of Article 278, institutions shall calculate the equity risk category add-on for a given netting set as follows:

$$
AddOn^{Equity} = \sum_{j} AddOn_{j}^{Equity}
$$

where:

$AddOn^{\text{Equity}}$ = the equity risk category add-on;

$j$ = the index that denotes all the equity risk hedging sets established in accordance with point (d) of Article 277a(1) and Article 277a(2) for the netting set; and

$AddOn^{\text{Equity}}$ = the equity risk category add-on for hedging set j calculated in accordance with paragraph 3.

3. Institutions shall calculate the equity risk category add-on for hedging set j as follows:

$$
AddOn_{j}^{Equity} = \epsilon_{j} \sqrt{ \left( \sum_{k} \rho_{k}^{Equity} \cdot AddOn(Entity_{k}) \right)^{2} + \sum_{k} \left( 1 - \left(\rho_{k}^{Equity}\right)^{2} \right) \cdot \left( AddOn(Entity_{k}) \right)^{2} }
$$

where:

$AddOn^{\text{Equity}}_{j}$ = the equity risk category add-on for hedging set j;

$\epsilon_{j}$ = the hedging set supervisory factor coefficient of hedging set j determined in accordance with Article 280;

$k$ = the index that denotes the equity reference entities of the netting set established in accordance with paragraph 1;

$\rho^{\text{Equity}}_{k}$ = the correlation factor of the equity reference entity k; where the equity reference entity k has been established in accordance with point (a) of paragraph 1, $\rho_{k}^{Equity} = 50\,\%$; where the equity reference entity k has been established in accordance with point (b) of paragraph 1, $\rho_{k}^{Equity} = 80\,\%$; and $AddOn (\text{Entity}_{k})$ = the add-on for the equity reference entity k determined in accordance with paragraph 4.

4. Institutions shall calculate the add-on for the equity reference entity k as follows:

$$
AddOn(Entity_{k}) = SF_{k}^{Equity} \cdot EffNot_{k}^{Equity}
$$

where:

$AddOn (\text{Entity}_{k})$ = the add-on for the equity reference entity k;

$SF^{\text{Equity}}_{k}$ = the supervisory factor applicable to the equity reference entity k; where the equity reference entity k has been established in accordance with point (a) of paragraph 1, $SF_{k}^{Equity} = 32\,\%$; where the equity reference entity k has been established in accordance with point (b) of paragraph 1, $SF_{k}^{Equity} = 20\,\%$; and $EffNot^{\text{Equity}}_{k}$ = the effective notional amount of the equity reference entity k calculated as follows:

$$
EffNot_{k}^{Equity} = \sum_{l \in \text{Equity reference entity } k} RiskPosition_{l}
$$

where:

$l$ = the index that denotes the risk position.
