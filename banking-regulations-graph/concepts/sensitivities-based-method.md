---
title: "Sensitivities-based method"
description: "Main component of the alternative standardised approach: own funds requirements for delta, vega and curvature risk, aggregated within buckets, across buckets and across correlation scenarios"
aliases: ["SBM"]
tags: ["concept", "tier-2", "market-risk", "crr"]
timestamp: 2026-11-11
---

# Sensitivities-based method

The sensitivities-based method is the main component of the [alternative standardised approach](alternative-standardised-approach.md). It measures how the value of positions changes when prescribed [risk factors](risk-factor.md) move, weights those [sensitivities](sensitivity.md) with regulatory risk weights and aggregates them with regulatory correlations into an own funds requirement.

## Components

The own funds requirement under the method aggregates three requirements (Art. 325e(1)):

- **delta risk**: changes in value due to movements in non-volatility related risk factors;
- **vega risk**: changes in value due to movements in volatility-related risk factors;
- **[curvature risk](curvature-risk.md)**: changes in value due to movements in the main non-volatility related risk factors not captured by delta risk.

Instruments with optionality (for example calls, puts, caps, floors, swap options, barrier options and exotic options) are subject to all three. Embedded options, such as prepayment or behavioural options, are treated as stand-alone option positions. Instruments without optionality (cash flows linear in the underlying's notional) are subject to delta risk only. An institution may choose, after notifying its competent authority three months in advance, to apply curvature risk to them as well. Risks from exotic underlyings are left to the [residual risk add-on](residual-risk-add-on.md) (Art. 325e(2) and (3)).

## Delta and vega aggregation

For each [risk class](risk-class.md) (Art. 325f):

1. Calculate the sensitivity of every instrument to each applicable delta or vega risk factor, separately for each risk factor.
2. Assign the sensitivities to a [bucket](bucket.md) $b$.
3. Within each bucket, net positive and negative sensitivities to the same risk factor, giving the net sensitivity $s_{k}$.
4. Multiply each net sensitivity by its [risk weight](risk-weights-and-correlations-asa.md):

$$
WS_{k} = RW_{k} \cdot s_{k}
$$

5. Aggregate the weighted sensitivities within the bucket, using the intra-bucket correlations $\rho_{kl}$, with the quantity under the square root floored at zero:

$$
K_{b} = \sqrt{ \sum_{k} WS_{k}^{2} + \sum_{k} \sum_{k \neq l} \rho_{kl} WS_{k} WS_{l} }
$$

6. Aggregate across buckets using the inter-bucket correlations $\gamma_{bc}$, giving the risk-class specific own funds requirement:

$$
\text{Risk-class specific own funds requirement for delta or vega risk} = \sqrt{ \sum_{b} K_{b}^{2} + \sum_{b} \sum_{c \neq b} \gamma_{bc} S_{b} S_{c} }
$$

where $S_{b}$ = $\sum_{k} WS_{k}$ for all risk factors in bucket b and $S_{c}$ = $\sum_{k} WS_{k}$ in bucket c. Where these values make the sum under the square root negative, the institution uses the alternative specification (Art. 325f(8)):

$S_{b} = \max\left[\min\left(\sum_{k} WS_{k}, K_{b}\right), -K_{b}\right]$ for all risk factors in bucket b and

$S_{c} = \max\left[\min\left(\sum_{k} WS_{k}, K_{c}\right), -K_{c}\right]$ for all risk factors in bucket c.

No diversification or hedging benefit is recognised between vega and delta risk factors. Vega and delta risk charges are aggregated by simple summation (Art. 325ay(4)).

## Correlation scenarios

The risk-class calculations for delta, vega and curvature risk are run three times per risk class, each with a different set of correlations (Art. 325h(2)):

- **medium correlations**: $\rho_{kl}$ and $\gamma_{bc}$ as set out in Section 6;
- **high correlations**: $\rho_{kl}$ and $\gamma_{bc}$ multiplied by 1,25, capped at 100 %;
- **low correlations**: $\rho_{kl}$ replaced by

$$
\rho_{kl}^{low} = \max(2 \cdot \rho_{kl} - 100\,\%;\ 75\,\% \cdot \rho_{kl})
$$

and $\gamma_{bc}^{low} = \max(2 \cdot \gamma_{bc} - 100\,\%;\ 75\,\% \cdot \gamma_{bc})$.

For each scenario the delta, vega and curvature risk-class requirements are summed. The own funds requirement under the sensitivities-based method is the highest of the three scenario results (Art. 325h(3) and (4)).

## Special treatments

- **Index and multi-underlying instruments** (Art. 325i): look-through to the constituents for delta and curvature risk, except for an index in the [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md), which gets a single sensitivity. For vega risk, look-through or a single sensitivity. A listed equity or credit index may get a single sensitivity if its constituents and weights are known, it has at least 20 constituents, no constituent is more than 25 % of its market capitalisation, the largest tenth of constituents is not more than 60 %, and its total market capitalisation is at least EUR 40 billion. A single sensitivity goes to one bucket if more than 75 % of the constituents would map to it, otherwise to the index bucket.
- **Collective investment undertakings** (Art. 325j): look-through to the underlying positions monthly, or, for institutions meeting Art. 104(8), point (b), treatment as a single equity position in the 'other sector' bucket, or use of a hypothetical portfolio based on the CIU's mandate. A CIU tracking an index with an annualised return difference below 1 % may be treated as a position in that index.
- **Underwriting positions** (Art. 325k): the net sensitivities of underwriting positions in debt or equity instruments may be scaled by a factor that depends on the business day since the institution became unconditionally committed ("business day 0"):

| Business day | Factor |
|---|---|
| 0 | 0 % |
| 1 | 10 % |
| 2 and 3 | 25 % |
| 4 | 50 % |
| 5 | 75 % |
| After 5 | 100 % |

## Related

- [alternative standardised approach](alternative-standardised-approach.md) - parent approach
- [sensitivity](sensitivity.md) - input
- [risk factor](risk-factor.md) - input
- [risk class](risk-class.md) - the calculation runs per risk class
- [bucket](bucket.md) - level of the first aggregation
- [curvature risk](curvature-risk.md) - component
- [risk weights and correlations](risk-weights-and-correlations-asa.md) - parameters
- [residual risk add-on](residual-risk-add-on.md) - covers what this method does not, such as exotic underlyings

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325e.md]]" - components
- resource: "[[sources/capital-requirements-regulation/crr-article-325f.md]]" - delta and vega aggregation
- resource: "[[sources/capital-requirements-regulation/crr-article-325h.md]]" - correlation scenarios
- resource: "[[sources/capital-requirements-regulation/crr-article-325i.md]]" - index instruments
- resource: "[[sources/capital-requirements-regulation/crr-article-325j.md]]" - collective investment undertakings
- resource: "[[sources/capital-requirements-regulation/crr-article-325k.md]]" - underwriting positions
- resource: "[[sources/capital-requirements-regulation/crr-article-325ay.md]]" - no benefit between delta and vega
