---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 5"
chapter_name: "Securitisation"
section: "Section 3"
section_name: "Calculation of risk-weighted exposure amounts"
sub_section: "Sub-section 3"
sub_section_name: "Methods to calculate risk-weighted exposure amounts"
article: "261"
article_title: "Calculation of risk-weighted exposure amounts under the Standardised Approach (SEC-SA)"
description: "CRR Article 261: Calculation of risk-weighted exposure amounts under the Standardised Approach (SEC-SA)"
tags: ["crr", "article", "part-three", "title-ii", "chapter-5", "section-3", "sub-section-3"]
amended_by: ["M5"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "362-364"
timestamp: 2026-11-06
---

# Article 261 - Calculation of risk-weighted exposure amounts under the Standardised Approach (SEC-SA)

1. Under the SEC-SA, the risk-weighted exposure amount for a position in a securitisation shall be calculated by multiplying the exposure value of the position as calculated in accordance with Article 248 by the applicable risk weight determined as follows, in all cases subject to a floor of 15 %:

RW = 1 250 % when $D \leq K$ A

$$
\begin{cases}
RW = 12.5 \cdot K_{SSFA(K_{A})} & \text{when } A \geq K_{A} \\
RW = \left[\left(\frac{K_{A} - A}{D - A}\right) \cdot 12.5\right] + \left[\left(\frac{D - K_{A}}{D - A}\right) \cdot 12.5 \cdot K_{SSFA(K_{A})}\right] & \text{when } A < K_{A} < D
\end{cases}
$$

where:

D is the detachment point as determined in accordance with Article 256;

A is the attachment point as determined in accordance with Article 256;

$K_{A}$ is a parameter calculated in accordance with paragraph 2;

$$
K_{SSFA(K_{A})} = \frac{e^{a \cdot u} - e^{a \cdot l}}{a(u - l)}
$$

where:

$$
a = - ( 1 / ( p \cdot K_{A} ) )
$$

$$
u = D - K_{A}
$$

$$
l = \max ( A - K_{A} ; 0 )
$$

$p$ = 1 for a securitisation exposure that is not a re-securitisation exposure

2. For the purposes of paragraph 1, $K_{A}$ shall be calculated as follows:

$$
K_{A} = (1 - W) \cdot K_{SA} + W \cdot 0.5
$$

where:

$K_{SA}$ is the capital charge of the underlying pool as defined in Article 255;

$W$ = ratio of:

(a) the sum of the nominal amount of underlying exposures in default, to

(b) the sum of the nominal amount of all underlying exposures.

For these purposes, an exposure in default shall mean an underlying exposure which is either: (i) 90 days or more past due; (ii) subject to bankruptcy or insolvency proceedings; (iii) subject to foreclosure or similar proceeding; or (iv) in default in accordance with the securitisation documentation.

Where an institution does not know the delinquency status for 5 % or less of underlying exposures in the pool, the institution may use the SEC-SA subject to the following adjustment in the calculation $K_{A}$:

$$
K_{A} = \left( \frac{EAD_{\text{Subpool 1 where W known}}}{EAD\ \text{Total}} \times K_{A}^{\text{Subpool 1 where W known}} \right) + \frac{EAD_{\text{Subpool 2 where W unknown}}}{EAD\ \text{Total}}
$$

Where the institution does not know the delinquency status for more than 5 % of underlying exposures in the pool, the position in the securitisation must be risk-weighted at 1 250 %.

3. Where an institution has a securitisation position in the form of a derivative to hedge market risks, including interest rate or currency risks, the institution may attribute to that derivative an inferred risk weight equivalent to the risk weight of the reference position calculated in accordance with this Article.

For the purposes of this paragraph, the reference position shall be the position that is pari passu in all respects to the derivative or, in the absence of such pari passu position, the position that is immediately subordinate to the derivative.
