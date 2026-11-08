---
title: "Curvature risk"
description: "Component of the sensitivities-based method capturing the non-linear change in value of options from large moves in the main risk factors"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Curvature risk

Curvature risk is "the risk of changes in the value of an instrument due to movements in the main non-volatility related risk factors not captured by the own funds requirements for delta risk" (Art. 325e(1), point (c)). In the [sensitivities-based method](sensitivities-based-method.md) it is measured by fully repricing each instrument under an upward and a downward shift of each [risk factor](risk-factor.md), and removing the part already explained by the delta [sensitivity](sensitivity.md).

It applies to instruments with optionality, and to instruments without optionality only if the institution has chosen so under Art. 325e(3).

## Net curvature risk positions

For each risk factor $k$, on a net basis across all positions containing it (Art. 325g(1) and (2)):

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

where $x_{k}$ is the current value of risk factor $k$, $V_{i}$ the value of instrument $i$ from the institution's pricing model (at the current value, or after an upward or downward shift of risk factor $k$), $RW_{k}^{Curvature}$ the curvature risk weight and $s_{ik}$ the delta sensitivity of instrument $i$ to risk factor $k$ under Art. 325r.

For curves of risk factors in the general interest rate, credit spread and commodity risk classes, the calculation is done for the entire curve, and $s_{ik}$ is the sum of the delta sensitivities across all tenors of the curve (Art. 325g(3)).

## Aggregation

Within a [bucket](bucket.md) (Art. 325g(4)):

$$
K_{b} = \begin{cases} \max(K_{b}^{+}, K_{b}^{-}), & \text{where } K_{b}^{+} \neq K_{b}^{-} \\ K_{b}^{+}, & \text{where } K_{b}^{+} = K_{b}^{-} \text{ and } \sum_{k} CVR_{k}^{+} > \sum_{k} CVR_{k}^{-} \\ K_{b}^{-}, & \text{otherwise} \end{cases}
$$

$$
K_{b}^{+} = \sqrt{ \max\left( 0, \sum_{k} \max(CVR_{k}^{+}, 0)^{2} + \sum_{l \neq k} \sum_{k} \rho_{kl}\, CVR_{k}^{+} CVR_{l}^{+} \psi(CVR_{k}^{+}, CVR_{l}^{+}) \right) };
$$

$$
K_{b}^{-} = \sqrt{ \max\left( 0, \sum_{k} \max(CVR_{k}^{-}, 0)^{2} + \sum_{l \neq k} \sum_{k} \rho_{kl}\, CVR_{k}^{-} CVR_{l}^{-} \psi(CVR_{k}^{-}, CVR_{l}^{-}) \right) };
$$

$$
\psi(x, y) = \begin{cases} 0, & \text{where } x < 0 \text{ and } y < 0 \\ 1, & \text{otherwise} \end{cases}
$$

with $\rho_{kl}$ the intra-bucket correlations of Section 6.

For the "other sector" buckets (bucket 18 of Art. 325ah, bucket 18 of Art. 325ak, bucket 25 of Art. 325am and bucket 11 of Art. 325ap) a simple formula is used instead (Art. 325g(5)):

$$
K_{b} = \max\left( \sum_{k} \max(CVR_{k}^{+}, 0),\ \sum_{k} \max(CVR_{k}^{-}, 0) \right)
$$

Across the buckets of a [risk class](risk-class.md), giving the risk-class own funds requirement for curvature risk (Art. 325g(6)):

$$
RCCR = \sqrt{ \max\left( 0, \sum_{b} K_{b}^{2} + \sum_{c \neq b} \sum_{b} \gamma_{bc} S_{b} S_{c} \psi(S_{b}, S_{c}) \right) }
$$

$$
S_{b} = \begin{cases} \sum_{k} CVR_{k}^{+}, & \text{where } K_{b} = K_{b}^{+} \text{ in accordance with paragraph 4} \\ \sum_{k} CVR_{k}^{-}, & \text{otherwise} \end{cases}
$$

The own funds requirement for curvature risk is the sum of the risk-class requirements across all risk classes to which at least one risk factor of the instruments belongs (Art. 325g(7)).

## Parameters

- Buckets are those used for delta risk, unless specified otherwise (Art. 325ax(4)).
- For foreign exchange and equity, the curvature risk weights are relative shifts equal to the delta risk weights. For general interest rate, credit spread and commodity risk, the curvature risk weight is a parallel shift of all vertices of the curve, based on the highest delta risk weight of the bucket (Art. 325ax(5) and (6)).
- Curvature correlations are the squares of the corresponding delta correlations $\rho_{kl}$ and $\gamma_{bc}$ (Art. 325ay(5)). See [risk weights and correlations](risk-weights-and-correlations-asa.md).
- There is no curvature requirement for inflation and cross-currency basis risk (Art. 325l(9)) or for equity repo rates (Art. 325o(4)).
- For foreign exchange, an institution may divide the curvature components by 1,5 where the underlying exchange rate does not involve its reporting or base currency, or, with permission, consistently for all foreign exchange risk factors (Art. 325q(5) and (6)).

## Related

- [sensitivities-based method](sensitivities-based-method.md) - parent method
- [sensitivity](sensitivity.md) - the delta sensitivity is removed from the repricing result
- [risk factor](risk-factor.md) - curvature risk factors per risk class
- [risk weights and correlations](risk-weights-and-correlations-asa.md) - curvature risk weights and correlations

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325e.md]]" - definition, scope
- resource: "[[sources/capital-requirements-regulation/crr-article-325g.md]]" - calculation
- resource: "[[sources/capital-requirements-regulation/crr-article-325l.md]]" - no curvature for inflation and cross-currency basis
- resource: "[[sources/capital-requirements-regulation/crr-article-325o.md]]" - no curvature for equity repo rates
- resource: "[[sources/capital-requirements-regulation/crr-article-325q.md]]" - foreign exchange division by 1,5
- resource: "[[sources/capital-requirements-regulation/crr-article-325ax.md]]" - curvature risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325ay.md]]" - curvature correlations
