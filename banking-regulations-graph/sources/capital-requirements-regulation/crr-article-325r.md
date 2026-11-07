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
section: "Section 3"
section_name: "Risk factor and sensitivity definitions"
sub_section: "Sub-section 2"
sub_section_name: "Sensitivity definitions"
article: "325r"
article_title: "Delta risk sensitivities"
description: "CRR Article 325r: Delta risk sensitivities"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1a", "section-3", "sub-section-2"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "491-493"
timestamp: 2026-11-06
---

# Article 325r - Delta risk sensitivities

1. Institutions shall calculate delta general interest rate risk (GIRR) sensitivities as follows:

(a) the sensitivities to risk factors consisting of risk-free rates shall be calculated as follows:

$$
S_{r_{kt}} = \frac{V_{i}(r_{kt} + 0{,}0001,\ x,\ y \ldots) - V_{i}(r_{kt},\ x,\ y \ldots)}{0{,}0001}
$$

where:

$S_{r kt}$ = the sensitivities to risk factors consisting of risk-free rates;

$r_{kt}$ = the rate of a risk-free curve k with maturity t;

$V_{i} (.)$ = the pricing function of instrument i; and

$x, y$ = risk factors other than $r_{kt}$ in the pricing function $V_{i}$;

(b) the sensitivities to risk factors consisting of inflation risk and cross-currency basis shall be calculated as follows:

$$
S_{x_{j}} = \frac{V_{i}(\overline{x}_{ji} + 0{,}0001\,\overline{I_{m}},\ y,\ z \ldots) - V_{i}(\overline{x}_{ji},\ y,\ z \ldots)}{0{,}0001}
$$

where:

$S_{x j}$ = the sensitivities to risk factors consisting of inflation risk and cross-currency basis;

$\overline{x}_{ji}$ = a vector of m components representing the implied inflation curve or the cross-currency basis curve for a given currency j with m being equal to the number of inflation or cross-currency related variables used in the pricing model of instrument i;

$I_{m}$ = the unity matrix of dimension $(1 \times m)$;

$V_{i} (.)$ = the pricing function of the instrument i; and

$y, z$ = other variables in the pricing model.

2. Institutions shall calculate the delta credit spread risk sensitivities for all securitisation and non-securitisation positions as follows:

$$
S_{CS_{kt}} = \frac{V_{i}(CS_{kt} + 0{,}0001,\ x,\ y \ldots) - V_{i}(CS_{kt},\ x,\ y \ldots)}{0{,}0001}
$$

where:

$S_{CS kt}$ = the delta credit spread risk sensitivities for all securitisation and non-securitisation positions;

$\text{cs}_{kt}$ = the value of the credit spread rate of an issuer j at maturity t;

$V_{i} (.)$ = the pricing function of instrument i; and $x, y$ = risk factors other than $\text{cs}_{kt}$ in the pricing function $V_{i}$.

3. Institutions shall calculate delta equity risk sensitivities as follows:

(a) the sensitivities to risk factors consisting of equity spot prices shall be calculated as follows:

$$
S_{k} = \frac{V_{i}(1{,}01\ EQ_{k},\ x,\ y,\ \ldots) - V_{i}(EQ_{k},\ x,\ y,\ \ldots)}{0{,}01}
$$

where:

$s_{k}$ = the sensitivities to risk factors consisting of equity spot prices;

k = a specific equity security;

$EQ_{k}$ = the value of the spot price of that equity security;

$V_{i} (.)$ = the pricing function of instrument i; and $x, y$ = risk factors other than $EQ_{k}$ in the pricing function $V_{i}$;

(b) the sensitivities to risk factors consisting of equity repo rates shall be calculated as follows:

$$
S_{x_{k}} = \frac{V_{i}(\overline{x}_{ki} + 0{,}0001\,\overline{I_{m}},\ y,\ z \ldots) - V_{i}(\overline{x}_{ji},\ y,\ z \ldots)}{0{,}0001}
$$

where:

$S_{x k}$ = the sensitivities to risk factors consisting of equity repo rates;

$k$ = the index that denotes the equity;

$\overline{x}_{ki}$ = a vector of m components representing the repo term structure for a specific equity k with m being equal to the number of repo rates corresponding to different maturities used in the pricing model of instrument i;

$I_{m}$ = the unity matrix of dimension $(1 \cdot m)$;

$V_{i} (.)$ = the pricing function of the instrument i; and

$y, z$ = risk factors other than $x_{ki}$ in the pricing function $V_{i}$.

4. Institutions shall calculate the delta commodity risk sensitivities to each risk factor k as follows:

$$
S_{k} = \frac{V_{i}(1{,}01\ CTY_{k},\ \gamma,\ z \ldots) - V_{i}(CTY_{k},\ \gamma,\ z \ldots)}{0{,}01}
$$

where:

$s_{k}$ = the delta commodity risk sensitivities;

k = a given commodity risk factor;

$CTY_{k}$ = the value of risk factor k;

$V_{i} (.)$ = the pricing function of instrument i; and

$y, z$ = risk factors other than $CTY_{k}$ in the pricing model of instrument i.

5. Institutions shall calculate the delta foreign exchange risk sensitivities to each foreign exchange risk factor k as follows:

$$
S_{k} = \frac{V_{i}(1{,}01\ FX_{k},\ y,\ z \ldots) - V_{i}(FX_{k},\ y,\ z \ldots)}{0{,}01}
$$

where:

$s_{k}$ = the delta foreign exchange risk sensitivities;

k = a given foreign exchange risk factor;

$FX_{k}$ = the value of the risk factor;

$V_{i} (.)$ = the pricing function of instrument i; and

$y, z$ = risk factors other than $FX_{k}$ in the pricing model of instrument i.
