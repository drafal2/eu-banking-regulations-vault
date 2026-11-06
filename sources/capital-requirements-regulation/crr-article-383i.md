---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE VI"
title_name: "OWN FUNDS REQUIREMENTS FOR CREDIT VALUATION ADJUSTMENT RISK"
article: "383i"
article_title: "Delta risk sensitivities"
description: "CRR Article 383i: Delta risk sensitivities"
tags: ["crr", "article", "part-three", "title-vi"]
amended_by: ["M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "595-599"
timestamp: 2026-11-06
---

# Article 383i - Delta risk sensitivities

1. Institutions shall calculate delta sensitivities consisting of interest rate risk factors as follows:

(a) the delta sensitivities of the aggregate CVA to risk factors consisting of risk-free rates, as well as of an eligible hedge to those risk factors, shall be calculated as follows:

$$
S_{r_{kt}}^{CVA} = \frac{V_{CVA}(r_{kt} + 0{,}0001, x, y \ldots) - V_{CVA}(r_{kt}, x, y \ldots)}{0{,}0001}
$$

$$
S_{r_{kt}}^{hedge_{i}} = \frac{V_{i}(r_{kt} + 0{,}0001, w, z \ldots) - V_{i}(r_{kt}, w, z \ldots)}{0{,}0001}
$$

where:

$S_{r_{kt}}^{CVA}$ = the sensitivities of the aggregate CVA to a risk-free rate risk factor;

$r_{kt}$ = the value of the risk-free rate risk factor k with maturity t;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $r_{kt}$ in $V_{CVA}$;

$S_{r_{kt}}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to a risk-free rate risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $r_{kt}$ in the pricing function $V_{i}$;

(b) the delta sensitivities to risk factors consisting of inflation rates as well as of an eligible hedge to those risk factors, shall be calculated as follows:

$$
S_{infl_{kt}}^{CVA} = \frac{V_{CVA}(infl_{kt} + 0{,}0001, x, y \ldots) - V_{CVA}(infl_{kt}, x, y \ldots)}{0{,}0001}
$$

$$
S_{infl_{kt}}^{hedge_{i}} = \frac{V_{i}(infl_{kt} + 0{,}0001, w, z \ldots) - V_{i}(infl_{kt}, w, z \ldots)}{0{,}0001}
$$

where:

$S_{infl_{kt}}^{CVA}$ = the sensitivities of the aggregate CVA to an inflation rate risk factor;

$\text{infl}_{kt}$ = the value of an inflation rate risk factor k with maturity t;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $\text{infl}_{kt}$ in $V_{CVA}$;

$S_{infl_{kt}}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to an inflation rate risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $\text{infl}_{kt}$ in the pricing function $V_{i}$.

2. Institutions shall calculate the delta sensitivities of the aggregate CVA to risk factors consisting of foreign exchange spot rates, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{FX_{k}}^{CVA} = \frac{V_{CVA}(FX_{k} \cdot 1{,}01, x, y \ldots) - V_{CVA}(FX_{k}, x, y \ldots)}{0{,}01}
$$

$$
S_{FX_{k}}^{hedge_{i}} = \frac{V_{i}(FX_{k} \cdot 1{,}01, w, z \ldots) - V_{i}(FX_{k}, w, z \ldots)}{0{,}01}
$$

where:

$S_{FX_{k}}^{CVA}$ = the sensitivities of the aggregate CVA to a foreign exchange spot rate risk factor;

$FX_{k}$ = the value of the foreign exchange spot rate risk factor k;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $FX_{k}$ in $V_{CVA}$;

$S_{FX_{k}}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to a foreign exchange spot rate risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $FX_{k}$ in the pricing function $V_{i}$.

3. Institutions shall calculate the delta sensitivities of the aggregate CVA to risk factors consisting of counterparty credit spread rates, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{ccs_{kt}}^{CVA} = \frac{V_{CVA}(ccs_{kt} + 0{,}0001, x, y \ldots) - V_{CVA}(ccs_{kt}, x, y \ldots)}{0{,}0001}
$$

$$
S_{ccs_{kt}}^{hedge_{i}} = \frac{V_{i}(ccs_{kt} + 0{,}0001, w, z \ldots) - V_{i}(ccs_{kt}, w, z \ldots)}{0{,}0001}
$$

where:

$S_{ccs_{kt}}^{CVA}$ = the sensitivities of the aggregate CVA to a counterparty credit spread rate risk factor;

$\text{ccs}_{kt}$ = the value of the counterparty credit spread rate risk factor k at maturity t;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $\text{ccs}_{kt}$ in $V_{CVA}$;

$S_{ccs_{kt}}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to a counterparty credit spread rate risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $\text{ccs}_{kt}$ in the pricing function $V_{i}$.

4. Institutions shall calculate the delta sensitivities of the aggregate CVA to risk factors consisting of reference credit spread rates, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{rcs_{kt}}^{CVA} = \frac{V_{CVA}(rcs_{kt} + 0{,}0001, x, y \ldots) - V_{CVA}(rcs_{kt}, x, y \ldots)}{0{,}0001}
$$

$$
S_{rcs_{kt}}^{hedge_{i}} = \frac{V_{i}(rcs_{kt} + 0{,}0001, w, z \ldots) - V_{i}(rcs_{kt}, w, z \ldots)}{0{,}0001}
$$

where:

$S_{rcs_{kt}}^{CVA}$ = the sensitivities of the aggregate CVA to a reference credit spread rate risk factor;

$\text{rcs}_{kt}$ = the value of the reference credit spread rate risk factor k at maturity t;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than $\text{ccs}_{kt}$ in $V_{CVA}$;

$S_{rcs_{kt}}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to a reference credit spread rate risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than $\text{ccs}_{kt}$ in the pricing function $V_{i}$.

5. Institutions shall calculate the delta sensitivities of the aggregate CVA to risk factors consisting of equity spot prices, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{EQ}^{CVA} = \frac{V_{CVA}(EQ \cdot 1{,}01, x, y \ldots) - V_{CVA}(EQ, x, y \ldots)}{0{,}01}
$$

$$
S_{EQ}^{hedge_{i}} = \frac{V_{i}(EQ \cdot 1{,}01, w, z \ldots) - V_{i}(EQ, w, z \ldots)}{0{,}01}
$$

where:

$S_{EQ}^{CVA}$ = the sensitivities of the aggregate CVA to an equity spot price risk factor;

$EQ$ = the value of the equity spot price;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than EQ in $V_{CVA}$;

$S_{EQ}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to an equity spot price risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than EQ in the pricing function $V_{i}$.

6. Institutions shall calculate the delta sensitivities of the aggregate CVA to risk factors consisting of commodity spot prices, as well as of an eligible hedge instrument to those risk factors, as follows:

$$
S_{CTY}^{CVA} = \frac{V_{CVA}(1{,}01 \cdot CTY, x, y \ldots) - V_{CVA}(CTY, x, y \ldots)}{0{,}01}
$$

$$
S_{CTY}^{hedge_{i}} = \frac{V_{i}(1{,}01 \cdot CTY, w, z \ldots) - V_{i}(CTY, w, z \ldots)}{0{,}01}
$$

where:

$S_{CTY}^{CVA}$ = the sensitivities of the aggregate CVA to a commodity spot price risk factor;

$CTY$ = the value of the commodity spot price;

$V_{CVA}$ = the aggregate CVA calculated by the regulatory CVA model;

$x, y$ = risk factors other than CTY in $V_{CVA}$;

$S_{CTY}^{hedge_{i}}$ = the sensitivities of the eligible hedge i to a commodity spot price risk factor;

$V_{i}$ = the pricing function of the eligible hedge i;

$w, z$ = risk factors other than CTY in the pricing function $V_{i}$.
