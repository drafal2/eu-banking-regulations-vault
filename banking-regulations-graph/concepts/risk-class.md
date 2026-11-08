---
title: "Risk class"
description: "Top-level category of risk factors in the sensitivities-based method, such as general interest rate risk or equity risk"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Risk class

A risk class is a top-level category of market risk factors. In the [sensitivities-based method](sensitivities-based-method.md) all calculations are done per risk class, and the risk-class results are then added up.

## Market risk (alternative standardised approach)

For Part Three, Title IV, Chapter 1a, 'risk class' means one of seven categories (Art. 325d(1)):

1. general interest rate risk (GIRR);
2. credit spread risk (CSR) for non-securitisation;
3. credit spread risk for securitisation not included in the [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) (non-ACTP CSR);
4. credit spread risk for securitisation included in the alternative correlation trading portfolio (ACTP CSR);
5. equity risk;
6. commodity risk;
7. foreign exchange risk.

How risk classes are used:

- Each risk class has its own [risk factors](risk-factor.md) (Art. 325l to 325q) and its own [buckets](bucket.md), [risk weights and correlations](risk-weights-and-correlations-asa.md) (Art. 325ae to 325ay).
- The delta, vega and curvature calculations give a risk-class specific own funds requirement for each risk class (Art. 325f(8) and 325g(6)).
- They are run three times per risk class, once per correlation scenario, and summed per scenario (Art. 325h).
- Vega risk weights are set per risk class (Art. 325ax(2)).

## CVA risk

The CRR also defines 'risk class' separately for the own funds requirements for CVA risk, with different categories (Art. 383(2)). That context is not covered in this note yet.

## Related

- [sensitivities-based method](sensitivities-based-method.md) - the calculation runs per risk class
- [bucket](bucket.md) - sub-category within a risk class
- [risk factor](risk-factor.md) - risk factors are defined per risk class
- [sensitivity](sensitivity.md) - calculated for each risk factor of a risk class
- [risk weights and correlations](risk-weights-and-correlations-asa.md) - set per risk class
- [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) - ACTP credit spread risk is a separate risk class

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325d.md]]" - definition, point (1)
- resource: "[[sources/capital-requirements-regulation/crr-article-325f.md]]" - risk-class specific requirement for delta and vega
- resource: "[[sources/capital-requirements-regulation/crr-article-325g.md]]" - risk-class requirement for curvature
- resource: "[[sources/capital-requirements-regulation/crr-article-325h.md]]" - aggregation per risk class
- resource: "[[sources/capital-requirements-regulation/crr-article-325ax.md]]" - vega risk weights per risk class
- resource: "[[sources/capital-requirements-regulation/crr-article-383.md]]" - risk class for CVA risk
