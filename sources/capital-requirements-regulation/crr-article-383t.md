---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE VI"
title_name: "OWN FUNDS REQUIREMENTS FOR CREDIT VALUATION ADJUSTMENT RISK"
article: "383t"
article_title: "Intra-bucket correlations for reference credit spread risk"
description: "CRR Article 383t: Intra-bucket correlations for reference credit spread risk"
tags: ["crr", "article", "part-three", "title-vi"]
amended_by: ["M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "607-607"
timestamp: 2026-11-06
---

# Article 383t - Intra-bucket correlations for reference credit spread risk

1. Between two sensitivities $WS_{k}$ and $WS_{l}$, resulting from risk exposures assigned to sector buckets 1 to 10, 12 to 18 and 20 of Article 383s(1), Table 1, the correlation parameter $\rho_{kl}$ shall be set as follows:

$$
\rho_{kl} = \rho_{kl}^{(tenor)} \cdot \rho_{kl}^{(name)} \cdot \rho_{kl}^{(quality)}
$$

where:

$\rho_{kl}^{(tenor)}$ shall be equal to 1 where the two vertices of the sensitivities k and l are identical, otherwise it shall be equal to 90 %;

$\rho_{kl}^{(name)}$ shall be equal to 1 where the two names of sensitivities k and l are identical, 90 % if the two names are distinct but legally related, otherwise it shall be equal to 50 %;

$\rho_{kl}^{(quality)}$ shall be equal to 1 where the two names are both in buckets 1 to 10, are both in buckets 12 to 18, or are both in bucket 20, otherwise it shall be equal to 80 %.

2. Between two sensitivities $WS_{k}$ and $WS_{l}$, resulting from risk exposures assigned to sector buckets 11 and 19, the correlation parameter $\rho_{kl}$ shall be set as follows:

$$
\rho_{kl} = \rho_{kl}^{(tenor)} \cdot \rho_{kl}^{(name)} \cdot \rho_{kl}^{(quality)}
$$

where:

$\rho_{kl}^{(tenor)}$ shall be equal to 1 where the two vertices of the sensitivities k and l are identical, otherwise it shall be equal to 90 %;

$\rho_{kl}^{(name)}$ shall be equal to 1 where the two names of sensitivities k and l are identical and the two indices are of the same series, 90 % if the two indices are the same but of distinct series, otherwise it shall be equal to 80 %;

$\rho_{kl}^{(quality)}$ shall be equal to 1 where the two names are both in bucket 11 or both in bucket 19, otherwise it shall be equal to 80 %.
