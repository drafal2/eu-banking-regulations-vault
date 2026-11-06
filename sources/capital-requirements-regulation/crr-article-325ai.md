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
article: "325ai"
article_title: "Intra-bucket correlations for credit spread risk for non-securitisations"
description: "CRR Article 325ai: Intra-bucket correlations for credit spread risk for non-securitisations"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-6", "sub-section-1"]
amended_by: ["M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "512-513"
timestamp: 2026-11-06
---

# Article 325ai - Intra-bucket correlations for credit spread risk for non-securitisations

1. The correlation parameter $\rho_{k l}$ between two sensitivities $WS_{k}$ and $WS_{l}$ within the same bucket shall be set as follows:

$$
\rho_{kl} = \rho_{kl}^{( \text{name} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

where:

$\rho_{kl}^{(\text{name})}$ shall be equal to 1 where the two names of sensitivities k and l are identical; it shall be equal to 35 % where the two names of sensitivities k and l are in buckets 1 to 18 in Article 325ah(1), Table 4, otherwise it shall be equal to 80 %;

$\rho_{kl}^{(\text{tenor})}$ shall be equal to 1 where the two vertices of the sensitivities k and l are identical, otherwise it shall be equal to 65 %; and

$\rho_{kl}^{(\text{basis})}$ shall be equal to 1 where the two sensitivities are related to the same curves, otherwise it shall be equal to 99,90 %.

2. The correlation parameters referred to in paragraph 1 of this Article shall not apply to bucket 18 in Table 4 of Article 325ah(1). The capital requirement for the delta risk aggregation formula within bucket 18 shall be equal to the sum of the absolute values of the net weighted sensitivities allocated to that bucket:

$$
K_{b(\text{bucket } 18)} = \sum_{k} \left| WS_{k} \right|
$$
