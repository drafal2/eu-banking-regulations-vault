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
article: "325an"
article_title: "Intra-bucket correlations for credit spread risk for securitisations not included in the ACTP"
description: "CRR Article 325an: Intra-bucket correlations for credit spread risk for securitisations not included in the ACTP"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-6", "sub-section-1"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "516-517"
timestamp: 2026-11-06
---

# Article 325an - Intra-bucket correlations for credit spread risk for securitisations not included in the ACTP

1. Between two sensitivities $WS_{k}$ and $WS_{l}$ within the same bucket, the correlation parameter $\rho_{k l}$ shall be set as follows:

$$
\rho_{kl} = \rho_{kl}^{( \text{tranche} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

where:

$\rho_{kl}^{(\text{tranche})}$ shall be equal to 1 where the two names of sensitivities k and l are within the same bucket and are related to the same securitisation tranche (more than 80 % overlap in notional terms), otherwise it shall be equal to 40 %;

$\rho_{kl}^{(\text{tenor})}$ shall be equal to 1 where the two vertices of the sensitivities k and l are identical, otherwise it shall be equal to 80 %; and

$\rho_{kl}^{(\text{basis})}$ shall be equal to 1 where the two sensitivities are related to the same curves, otherwise it shall be equal to 99,90 %.

2. The correlation parameters referred to in paragraph 1 shall not apply to bucket 25 in Table 7 of Article 325am(1). The own funds requirement for the delta risk aggregation formula within bucket 25 shall be equal to the sum of the absolute values of the net weighted sensitivities allocated to that bucket:

$$
K_{b(\text{bucket } 25)} = \sum_{k} \left| WS_{k} \right|
$$
