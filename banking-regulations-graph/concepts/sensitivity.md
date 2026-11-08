---
title: "Sensitivity"
description: "Change in the value of a position for a small change in one risk factor, computed with the institution's pricing model; the input of the sensitivities-based method"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Sensitivity

A sensitivity is "the relative change in the value of a position, as a result of a change in the value of one of the relevant risk factors of the position, calculated with the institution's pricing model" (Art. 325d(2)). Sensitivities are the input of the [sensitivities-based method](sensitivities-based-method.md). There is one per instrument and [risk factor](risk-factor.md), and they are then netted and weighted per [bucket](bucket.md).

There are two kinds: **delta** sensitivities to non-volatility risk factors (Art. 325r) and **vega** sensitivities to implied volatilities (Art. 325s). [Curvature risk](curvature-risk.md) uses full repricing, but removes the delta sensitivity from the result.

## Delta sensitivities

General interest rate risk, risk-free rates (Art. 325r(1), point (a)), with $r_{kt}$ the rate of risk-free curve $k$ at maturity $t$:

$$
S_{r_{kt}} = \frac{V_{i}(r_{kt} + 0{,}0001,\ x,\ y \ldots) - V_{i}(r_{kt},\ x,\ y \ldots)}{0{,}0001}
$$

General interest rate risk, inflation and cross-currency basis (Art. 325r(1), point (b)), with $\overline{x}_{ji}$ the vector of $m$ components of the implied inflation curve or cross-currency basis curve for currency $j$:

$$
S_{x_{j}} = \frac{V_{i}(\overline{x}_{ji} + 0{,}0001\,\overline{I_{m}},\ y,\ z \ldots) - V_{i}(\overline{x}_{ji},\ y,\ z \ldots)}{0{,}0001}
$$

Credit spread risk, for all securitisation and non-securitisation positions (Art. 325r(2)), with $CS_{kt}$ the credit spread rate of an issuer at maturity $t$:

$$
S_{CS_{kt}} = \frac{V_{i}(CS_{kt} + 0{,}0001,\ x,\ y \ldots) - V_{i}(CS_{kt},\ x,\ y \ldots)}{0{,}0001}
$$

Equity spot prices (Art. 325r(3), point (a)), with $EQ_{k}$ the spot price of equity security $k$:

$$
S_{k} = \frac{V_{i}(1{,}01\ EQ_{k},\ x,\ y,\ \ldots) - V_{i}(EQ_{k},\ x,\ y,\ \ldots)}{0{,}01}
$$

Equity repo rates (Art. 325r(3), point (b)), with $\overline{x}_{ki}$ the vector of $m$ components of the repo term structure for equity $k$:

$$
S_{x_{k}} = \frac{V_{i}(\overline{x}_{ki} + 0{,}0001\,\overline{I_{m}},\ y,\ z \ldots) - V_{i}(\overline{x}_{ji},\ y,\ z \ldots)}{0{,}0001}
$$

Commodity (Art. 325r(4)), with $CTY_{k}$ the value of commodity risk factor $k$:

$$
S_{k} = \frac{V_{i}(1{,}01\ CTY_{k},\ \gamma,\ z \ldots) - V_{i}(CTY_{k},\ \gamma,\ z \ldots)}{0{,}01}
$$

Foreign exchange (Art. 325r(5)), with $FX_{k}$ the value of foreign exchange risk factor $k$:

$$
S_{k} = \frac{V_{i}(1{,}01\ FX_{k},\ y,\ z \ldots) - V_{i}(FX_{k},\ y,\ z \ldots)}{0{,}01}
$$

In all formulas $V_{i}(.)$ is the pricing function of instrument $i$, and the other arguments are the risk factors or variables other than the shifted one.

## Vega sensitivities

The vega sensitivity of an option to vega risk factor $k$, an implied volatility $vol_{k}$ expressed as a percentage (Art. 325s(1)):

$$
s_{k} = \frac{V_{i}(1{,}01 \cdot vol_{k}, x, y) - V_{i}(vol_{k}, x, y)}{0{,}01}
$$

- Options without a maturity are mapped to the longest prescribed maturity. Options without a strike or barrier, or with multiple strikes or barriers, use the institution's internal mapping. Both also attract the [residual risk add-on](residual-risk-add-on.md) (Art. 325s(2) and (3)).
- No vega risk is calculated for ACTP securitisation tranches without an implied volatility (Art. 325s(4)).

## Requirements on the computation

- Sensitivities are derived from the pricing models that serve as the basis for reporting profit and loss to senior management. Competent authorities may require institutions with internal model permission to use the pricing functions of their internal model (Art. 325t(1)).
- For delta sensitivities of options, implied volatilities may be held constant (Art. 325t(2)).
- For vega sensitivities, the underlying of the volatility risk factor follows a lognormal or normal distribution for general interest rate and credit spread risk, and a lognormal distribution for equity, commodity and foreign exchange risk (Art. 325t(3)).
- Sensitivities to credit valuation adjustments are not calculated (Art. 325t(4)).
- With permission, alternative definitions of delta sensitivities, or a linear transformation of alternative definitions for vega, may be used if they are used for internal risk management or profit and loss reporting, are more appropriate, and do not differ materially (Art. 325t(5) and (6)).
- The accuracy of sensitivity computations is part of the independent review of the alternative standardised approach (Art. 325c(6)).

## Related

- [sensitivities-based method](sensitivities-based-method.md) - uses sensitivities as input
- [risk factor](risk-factor.md) - what the sensitivity is measured against
- [risk class](risk-class.md) - sensitivities are grouped by risk class
- [bucket](bucket.md) - sensitivities are assigned to and netted within buckets
- [curvature risk](curvature-risk.md) - uses the delta sensitivity

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325d.md]]" - definition, point (2)
- resource: "[[sources/capital-requirements-regulation/crr-article-325r.md]]" - delta sensitivities
- resource: "[[sources/capital-requirements-regulation/crr-article-325s.md]]" - vega sensitivities
- resource: "[[sources/capital-requirements-regulation/crr-article-325t.md]]" - requirements on the computation
- resource: "[[sources/capital-requirements-regulation/crr-article-325c.md]]" - review of sensitivity computations
