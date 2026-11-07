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
article: "280e"
article_title: "Commodity risk category add-on"
description: "CRR Article 280e: Commodity risk category add-on"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "410-411"
timestamp: 2026-11-06
---

# Article 280e - Commodity risk category add-on

1. For the purposes of Article 278, institutions shall calculate the commodity risk category add-on for a given netting set as follows:

$$
AddOn^{Com} = \sum_{j} AddOn_{j}^{Com}
$$

where:

$AddOn^{\text{Com}}$ = the commodity risk category add-on;

$j$ = the index that denotes the commodity hedging sets established in accordance with point (e) of Article 277a(1) and with Article 277a(2) for the netting set; and

$AddOn^{\text{Com}}_{j}$ = the commodity risk category add-on for hedging set j calculated in accordance with paragraph 4.

2. For the purpose of calculating the add-on for a commodity hedging set of a given netting set in accordance with paragraph 4, institutions shall establish the relevant commodity reference types of each hedging set. Commodity derivative transactions shall be assigned to the same commodity reference type only where the underlying commodity instrument of those transactions has the same nature, irrespective of the delivery location and quality of the commodity instrument.

3. By way of derogation from paragraph 2, competent authorities may require an institution which is significantly exposed to the basis risk of different positions sharing the same nature as referred to in paragraph 2 to establish the commodity reference types for those positions using more characteristics than just the nature of the underlying commodity instrument. In such a situation, commodity derivative transactions shall be assigned the same commodity reference type only where they share those characteristics.

4. Institutions shall calculate the commodity risk category add-on for hedging set j as follows:

$$
AddOn_{j}^{Com} = \epsilon_{j} \sqrt{ \left( \rho^{Com} \cdot \sum_{k} AddOn(Type_{k}^{j}) \right)^{2} + \left(1 - (\rho^{Com})^{2}\right) \cdot \sum_{k} \left( AddOn(Type_{k}^{j}) \right)^{2} }
$$

where:

$AddOn^{\text{Com}}_{j}$ = the commodity risk category add-on for hedging set j;

$\epsilon_{j}$ = the hedging set supervisory factor coefficient of hedging set j determined in accordance with Article 280;

$\rho^{\text{Com}}$ = the correlation factor of the commodity risk category with a value equal to 40 %;

$k$ = the index that denotes the commodity reference types of the netting set established in accordance with paragraph 2; and $AddOn(Type_{k}^{j})$ = the add-on for the commodity reference type k calculated in accordance with paragraph 5.

5. Institutions shall calculate the add-on for the commodity reference type k as follows:

$$
AddOn(Type_{k}^{j}) = SF_{k}^{Com} \cdot EffNot_{k}^{Com}
$$

where:

$AddOn(Type_{k}^{j})$ = the add-on for the commodity reference type k; = the supervisory factor applicable to the commodity reference type k;

where the commodity reference type k corresponds to transactions allocated to the hedging set referred to in point (e) of Article 277a(1), excluding transactions concerning electricity, $SF_{k}^{Com} = 18\,\%$;; for transactions concerning electricity, $SF_{k}^{Com} = 40\,\%$;; and

$EffNot^{\text{Com}}_{k}$ = the effective notional amount of the commodity reference type k calculated as follows:

$$
EffNot_{k}^{Com} = \sum_{l \in \text{Commodity reference type } k} RiskPosition_{l}
$$

where:

$l$ = the index that denotes the risk position.
