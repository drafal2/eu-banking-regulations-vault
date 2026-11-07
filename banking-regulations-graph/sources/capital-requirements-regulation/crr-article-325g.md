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
section: "Section 2"
section_name: "Sensitivities-based method for calculating the own funds requirement"
article: "325g"
article_title: "Own funds requirements for curvature risk"
description: "CRR Article 325g: Own funds requirements for curvature risk"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-2"]
amended_by: ["M12"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "475-478"
timestamp: 2026-11-06
---

# Article 325g - Own funds requirements for curvature risk

1. Institutions shall perform the calculations laid down in paragraph 2 for each risk factor of the instruments subject to the own funds requirement for curvature risk, except for the risk factors referred to in paragraph 3.

For a given risk factor, institutions shall perform those calculations on a net basis across all the positions of the instruments subject to the own funds requirement for curvature risk that contain that risk factor.

2. For a given risk factor k included in one or more instruments referred to in paragraph 1, institutions shall calculate the upward net curvature risk position of that risk factor ($\left(CVR_{k}^{+}\right)$) and the downward net curvature risk position of that risk factor () as follows:

$$
CVR_{k}^{+} = -\sum_{i} CVR_{ik}^{+}
$$

$$
CVR_{k}^{-} = -\sum_{i} CVR_{ik}^{-}
$$

$$
CVR_{ik}^{+} = V_{i}\left( x_{k}^{RW(Curvature)^{+}} \right) - V_{i}(x_{k}) - RW_{k}^{Curvature} \times s_{ik}
$$

$$
CVR_{ik}^{-} = V_{i}\left( x_{k}^{RW(Curvature)^{-}} \right) - V_{i}(x_{k}) + RW_{k}^{Curvature} \times s_{ik}
$$

where:

$i$ = the index that denotes all the positions of instruments referred to in paragraph 1 and including risk factor k;

$x_{k}$ = the current value of risk factor k;

$V_{i} (x_{k})$ = the value of instrument i as estimated by the pricing model of the institution based on the current value of risk factor k;

$V_{i}\left(x_{k}^{RW(Curvature)^{+}} \right)$ = the value of instrument i as estimated by the pricing model of the institution based on an upward shift of the value of risk factor k;

$V_{i}\left(x_{k}^{RW(Curvature)^{-}} \right)$ = the value of instrument i as estimated by the pricing model of the institution based on a downward shift of the value of risk factor k;

$RW_{k}^{Curvature}$ = the risk weight applicable to risk factor k determined in accordance with Section 6;

$s_{ik}$ = the delta sensitivity of instrument i with respect to risk factor k, calculated in accordance with Article 325r.

3. By way of derogation from paragraph 2, for curves of risk factors that belong to the general interest rate risk (GIRR), credit spread risk (CSR) and commodity risk classes, institutions shall perform the calculations laid down in paragraph 6 at the level of the entire curve instead of at the level of each risk factor that belongs to the curve.

For the purposes of the calculation referred to in paragraph 2, where $x_{k}$ is a curve of risk factors allocated to the GIRR, CSR and commodity risk classes, $s_{ik}$ shall be the sum of the delta sensitivities to the risk factor of the curve across all tenors of the curve.

4. In order to determine a bucket-level own funds requirement for curvature risk, institutions shall aggregate, in accordance with the following formula the upward and downward net curvature risk positions, calculated in accordance with paragraph 2, of all the risk factors assigned to that bucket in accordance with Subsection 1 of Section 3:

$$
K_{b} = \begin{cases} \max(K_{b}^{+}, K_{b}^{-}), & \text{where } K_{b}^{+} \neq K_{b}^{-} \\ K_{b}^{+}, & \text{where } K_{b}^{+} = K_{b}^{-} \text{ and } \sum_{k} CVR_{k}^{+} > \sum_{k} CVR_{k}^{-} \\ K_{b}^{-}, & \text{otherwise} \end{cases}
$$

where:

$b$ = the index that denotes a bucket of a given risk class;

$K_{b}$ = own funds requirements for curvature risk for bucket b;

$$
K_{b}^{+} = \sqrt{ \max\left( 0, \sum_{k} \max(CVR_{k}^{+}, 0)^{2} + \sum_{l \neq k} \sum_{k} \rho_{kl}\, CVR_{k}^{+} CVR_{l}^{+} \psi(CVR_{k}^{+}, CVR_{l}^{+}) \right) };
$$

$$
K_{b}^{-} = \sqrt{ \max\left( 0, \sum_{k} \max(CVR_{k}^{-}, 0)^{2} + \sum_{l \neq k} \sum_{k} \rho_{kl}\, CVR_{k}^{-} CVR_{l}^{-} \psi(CVR_{k}^{-}, CVR_{l}^{-}) \right) };
$$

$$
\psi(x, y) = \begin{cases} 0, & \text{where } x < 0 \text{ and } y < 0 \\ 1, & \text{otherwise} \end{cases}
$$

;

$p_{kl}$ = the intra-bucket correlations between risk factors k and l as prescribed in Section 6;

$k, l$ = the indices that denote all the risk factors of instruments referred to in paragraph 1 that are assigned to bucket b;

$\left(CVR_{k}^{+}\right)$) = the upward net curvature risk position;

$\left(CVR_{k}^{-}\right)$) = the downward net curvature risk position.

5. By way of derogation from paragraph 4, for the bucket-level own funds requirements for curvature risk of bucket 18 of Article 325ah, of bucket 18 of Article 325ak, of bucket 25 of Article 325am and of bucket 11 of Article 325ap the following formula shall be used:

$$
K_{b} = \max\left( \sum_{k} \max(CVR_{k}^{+}, 0),\ \sum_{k} \max(CVR_{k}^{-}, 0) \right)
$$

6. Institutions shall calculate the risk-class own funds requirements for curvature risk (RCCR) by aggregating all the bucket-level own funds requirements for curvature risk within a given risk class as follows:

$$
RCCR = \sqrt{ \max\left( 0, \sum_{b} K_{b}^{2} + \sum_{c \neq b} \sum_{b} \gamma_{bc} S_{b} S_{c} \psi(S_{b}, S_{c}) \right) }
$$

where:

$b, c$ = the indices that denote all the buckets of a given risk class that corresponds to instruments referred to in paragraph 1;

$K_{b}$ = own funds requirements for curvature risk for bucket b;

$$
S_{b} = \begin{cases} \sum_{k} CVR_{k}^{+}, & \text{where } K_{b} = K_{b}^{+} \text{ in accordance with paragraph 4} \\ \sum_{k} CVR_{k}^{-}, & \text{otherwise} \end{cases}
$$

;

$$
\psi(x, y) = \begin{cases} 0, & \text{where } x < 0 \text{ and } y < 0 \\ 1, & \text{otherwise} \end{cases}
$$

;

$\gamma_{bc}$ = the inter-bucket correlations between buckets b and c as set out in Section 6.

7. The own funds requirement for curvature risk shall be the sum of the risk class own funds requirements for curvature risk calculated in accordance with paragraph 6 across all risk classes to which at least one risk factor of the instruments referred to in paragraph 1 belongs.
