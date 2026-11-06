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
section: "Section 6"
section_name: "Risk weights and correlations"
sub_section: "Sub-section 1"
sub_section_name: "Delta risk weights and correlations"
article: "325at"
article_title: "Intra-bucket correlations for commodity risk"
description: "CRR Article 325at: Intra-bucket correlations for commodity risk"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-6", "sub-section-1"]
amended_by: ["M8", "M12", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "520-521"
timestamp: 2026-11-06
---

# Article 325at - Intra-bucket correlations for commodity risk

1. For the purposes of this Article, any two commodities shall be considered distinct commodities where there exist in the market two contracts that are differentiated only by the underlying commodity to be delivered against each contract.

2. The correlation parameter $\rho_{k l}$ between two sensitivities $WS_{k}$ and $WS_{l}$ within the same bucket shall be set as follows:

$$
\rho_{kl} = \rho_{kl}^{( \text{commodity} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

where:

$\rho_{kl}^{(\text{commodity})}$ shall be equal to 1 where the two commodities of sensitivities k and l are identical, otherwise it shall be equal to the intra-bucket correlations in Table 10;

$\rho_{kl}^{(\text{tenor})}$ shall be equal to 1 where the two vertices of the sensitivities k and l are identical, otherwise it shall be equal to 99 %; and

$\rho_{kl}^{(\text{basis})}$ shall be equal to 1 where the two sensitivities are identical in the delivery location of a commodity, otherwise it shall be equal to 99,90 %.

3. The intra-bucket correlations $\rho_{kl}^{(\text{commodity})}$ are:

Table 10

|Col1|Table 10|Col3|
|---|---|---|
|Bucket number|Bucket name|Correlation<br>ρ kl (commodity)|
|1|Energy - solid combustibles|55 %|
|2|Energy - liquid combustibles|95 %|
|3|Energy - electricity and carbon trading|40 %|
|4|Freight|80 %|
|5|Metals – non-precious|60 %|
|6|Gaseous combustibles|65 %|
|7|Precious metals (including gold)|55 %|
|8|Grains and oilseed|45 %|
|9|Livestock and dairy|15 %|
|10|Softs and other agricultural commodities|40 %|
|11|Other commodity|15 %|

4. Notwithstanding paragraph 1, the following provisions apply:

(a) two risk factors that are allocated to bucket 3 in Table 10 and that concern electricity which is generated in different regions or is delivered at different periods under the contractual agreement shall be considered distinct commodity risk factors;

(b) two risk factors that are allocated to bucket 4 in Table 10 and that concern freight where the freight route or week of delivery differ shall be considered distinct commodity risk factors.
