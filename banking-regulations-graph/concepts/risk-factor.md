---
title: "Risk factor"
description: "Market variable, such as a risk-free rate at a given maturity or an equity spot price, against which sensitivities are measured in the sensitivities-based method"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Risk factor

A risk factor is a market variable that drives the value of a position, such as a risk-free rate at a given maturity, a credit spread, an equity spot price, a commodity price or an exchange rate. In the [sensitivities-based method](sensitivities-based-method.md) the CRR prescribes the delta, vega and curvature risk factors of each [risk class](risk-class.md) (Part Three, Title IV, Chapter 1a, Section 3, Subsection 1). [Sensitivities](sensitivity.md) are measured against them, and the risk factor definitions also set the [buckets](bucket.md) (Art. 325f(1)).

## Risk factors per risk class

| Risk class | Delta | Vega | Curvature |
|---|---|---|---|
| General interest rate (Art. 325l) | risk-free rates per currency at 0,25, 0,5, 1, 2, 3, 5, 10, 15, 20 and 30 years; inflation and cross-currency basis (over euro or US dollar) as vectors | implied volatilities of risk-free rates at 0,5, 1, 3, 5 and 10 years | one vector of risk-free rates per currency |
| Credit spread, non-securitisation (Art. 325m) | issuer credit spread rates at 0,5, 1, 3, 5 and 10 years, one per issuer and maturity | implied volatilities of issuer credit spreads at the same maturities | one vector of credit spreads per issuer |
| Credit spread, securitisation in the ACTP (Art. 325n(3)) | credit spreads of the issuers of the underlying exposures at 0,5, 1, 3, 5 and 10 years | implied volatilities of those credit spreads | credit spread curves of those issuers |
| Credit spread, securitisation not in the ACTP (Art. 325n(5)) | tranche credit spreads at 0,5, 1, 3, 5 and 10 years | implied volatilities of tranche credit spreads | same as delta, with a common risk weight |
| Equity (Art. 325o) | equity spot prices and equity repo rates (a repo curve is one risk factor) | implied volatilities of spot prices at 0,5, 1, 3, 5 and 10 years | equity spot prices |
| Commodity (Art. 325p) | spot prices per commodity type at 0,25 to 30 years | implied volatilities per commodity type at 0,5, 1, 3, 5 and 10 years | one vector of prices per commodity type |
| Foreign exchange (Art. 325q) | spot exchange rates against the reporting currency or base currency | implied volatilities of exchange rates at 0,5, 1, 3, 5 and 10 years | same as delta |

## Notable rules

- Risk-free rates come from the lowest credit risk money market instruments in the trading book, such as overnight index swaps. Otherwise they come from market-implied swap curves, and as a last resort from the most appropriate sovereign bond curve. In that last case the sovereign instrument is not exempted from credit spread risk (Art. 325l(2) and (3)).
- Inflation is one risk factor per currency, and cross-currency basis gives at most two risk factors per currency (over euro and over US dollar) (Art. 325l(5) and (6)).
- Two commodity prices of the same type and maturity are the same risk factor only where the legal terms on delivery location are identical (Art. 325p(2)).
- There is no vega or curvature requirement for equity repo rates (Art. 325o(3) and (4)), and no curvature requirement for inflation and cross-currency basis (Art. 325l(9)).
- With permission, an institution may express foreign exchange risk factors against a single base currency instead of its reporting currency, if it applies it consistently, it gives an appropriate risk representation, it matches internal risk management, and it is not chosen mainly to reduce own funds requirements. Translation risk is taken into account (Art. 325q(7)).
- Onshore and offshore variants of a currency need not be distinguished (Art. 325q(4)).

## Related

- [sensitivities-based method](sensitivities-based-method.md) - uses risk factors
- [risk class](risk-class.md) - risk factors are defined per risk class
- [sensitivity](sensitivity.md) - measured against a risk factor
- [bucket](bucket.md) - risk factor definitions set the buckets
- [curvature risk](curvature-risk.md) - curvature risk factors

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325f.md]]" - risk factors as input
- resource: "[[sources/capital-requirements-regulation/crr-article-325l.md]]" - general interest rate risk factors
- resource: "[[sources/capital-requirements-regulation/crr-article-325m.md]]" - credit spread, non-securitisation
- resource: "[[sources/capital-requirements-regulation/crr-article-325n.md]]" - credit spread, securitisation
- resource: "[[sources/capital-requirements-regulation/crr-article-325o.md]]" - equity
- resource: "[[sources/capital-requirements-regulation/crr-article-325p.md]]" - commodity
- resource: "[[sources/capital-requirements-regulation/crr-article-325q.md]]" - foreign exchange
