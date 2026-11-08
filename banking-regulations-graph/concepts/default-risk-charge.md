---
title: "Default risk charge"
description: "Component of the alternative standardised approach capturing the risk of sudden default of issuers, computed from weighted net jump-to-default amounts"
aliases: ["DRC", "own funds requirements for the default risk"]
tags: ["concept", "tier-2", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Default risk charge

The default risk charge (in the CRR: the own funds requirements for the default risk) is the component of the [alternative standardised approach](alternative-standardised-approach.md) that captures losses from the default of an issuer of a trading book position. It is based on [jump-to-default amounts](jump-to-default-amount.md), the estimated loss or gain if the obligor defaults, weighted by default risk weights.

## Scope

It applies to debt and equity instruments, to derivatives with those instruments as underlyings, and to derivatives whose pay-offs or fair values are affected by the default of an obligor other than the counterparty (Art. 325v(2)).

The charge is calculated separately for three types of instruments and the results are summed (Art. 325v(2)):

1. non-securitisations;
2. securitisations not included in the [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) (ACTP);
3. securitisations included in the ACTP.

No diversification benefit is recognised between the three (Art. 325ab).

Key definitions (Art. 325v(1)): a **long exposure** is one where the default of an issuer or group of issuers leads to a loss for the institution, a **short exposure** one where it leads to a gain. The **default risk weight** is "the percentage representing the estimated probability of the default of each obligor, according to the creditworthiness of that obligor".

## Non-securitisations

Net JTD amounts are multiplied by the default risk weight for their credit quality, whatever the type of counterparty (Art. 325y(1)). The credit quality category is the one the exposure would get under the standardised approach for credit risk (Art. 325y(6)):

| Credit quality category | Default risk weight |
|---|---|
| Credit quality step 1 | 0,5 % |
| Credit quality step 2 | 3 % |
| Credit quality step 3 | 6 % |
| Credit quality step 4 | 15 % |
| Credit quality step 5 | 30 % |
| Credit quality step 6 | 50 % |
| Unrated | 15 % |
| Defaulted | 100 % |

Exposures that would get a 0 % risk weight under the standardised approach for credit risk get a 0 % default risk weight (Art. 325y(2)).

The weighted net JTD amounts are allocated to three buckets (corporates, sovereigns, and local governments/municipalities) and aggregated within each bucket (Art. 325y(3) and (4)):

$$
DRC_{b} = \max\left\{ \left(\sum_{i \in long} RW_{i} \cdot net\ JTD_{i}\right) - WtS \cdot \left(\sum_{i \in short} RW_{i} \cdot \left|net\ JTD_{i}\right|\right);\ 0 \right\}
$$

where $WtS$ is a ratio recognising a benefit for hedging relationships within the bucket:

$$
WtS = \frac{\sum netJTD_{long}}{\sum netJTD_{long} + \sum \left|netJTD_{short}\right|}
$$

Long and short positions are aggregated for the whole bucket, regardless of credit quality step. The charge for non-securitisations is the simple sum of the bucket charges (Art. 325y(4) and (5)).

## Securitisations not included in the ACTP

- Net JTD amounts are multiplied by 8 % of the risk weight that the securitisation exposure would get in the non-trading book under the hierarchy of approaches of Part Three, Title II, Chapter 5, Section 3, including for STS securitisations, whatever the type of counterparty (Art. 325aa(1)).
- A maturity of one year is applied to all tranches where the risk weights come from SEC-IRBA and SEC-ERBA (Art. 325aa(2)).
- For individual cash securitisation exposures, the risk-weighted JTD amount is capped at the fair value of the position (Art. 325aa(3)).
- Buckets: one common bucket for all corporates, and 44 buckets, one per region (Asia, Europe, North America, rest of the world) for each of 11 asset classes (ABCP, auto loans/leases, RMBS, credit cards, CMBS, collateralised loan obligations, CDO-squared, SMEs, student loans, other retail, other wholesale) (Art. 325aa(4)). Exposures that cannot be assigned go to 'other retail', 'other wholesale' or 'rest of the world' (Art. 325aa(5)).
- Aggregation within each bucket uses the formula of Art. 325y(4), and the charge is the simple sum of the bucket charges (Art. 325aa(6) and (7)).

## Securitisations included in the ACTP

The ACTP charge covers securitisation exposures and their non-securitisation hedges. Those hedges are removed from the non-securitisation calculation (Art. 325ab).

Net JTD amounts are multiplied by the default risk weights of Art. 325y(1) and (2) for non-tranched products, and by the risk weights of Art. 325aa(1) for tranched products (Art. 325ad(1)). Buckets correspond to an index (Art. 325ad(2)). Within each bucket (Art. 325ad(3)):

$$
DRC_{b} = \sum_{i \in long} RW_{i} \cdot netJTD_{i} - WtS_{ACTP} \cdot \left( \sum_{i \in short} RW_{i} \cdot \left|netJTD_{i}\right| \right)
$$

where $WtS_{ACTP}$ is calculated like $WtS$, but using long and short positions across the entire ACTP. Across buckets (Art. 325ad(4)):

$$
DRC_{ACTP} = \max\left\{ \sum_{b} \left( \max\{DRC_{b}, 0\} + 0{,}5 \cdot \min\{DRC_{b}, 0\} \right);\ 0 \right\}
$$

## Related

- [alternative standardised approach](alternative-standardised-approach.md) - parent approach
- [jump-to-default amount](jump-to-default-amount.md) - input
- [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) - has its own default risk charge

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325v.md]]" - definitions, scope, three components
- resource: "[[sources/capital-requirements-regulation/crr-article-325y.md]]" - non-securitisations
- resource: "[[sources/capital-requirements-regulation/crr-article-325aa.md]]" - securitisations not in the ACTP
- resource: "[[sources/capital-requirements-regulation/crr-article-325ab.md]]" - ACTP scope, no diversification
- resource: "[[sources/capital-requirements-regulation/crr-article-325ad.md]]" - ACTP calculation
