---
title: "Bucket"
description: "Sub-category of positions with a similar risk profile within a risk class, to which a risk weight is assigned; the level at which sensitivities are first aggregated"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Bucket

A bucket is "a sub-category of positions within one risk class with a similar risk profile to which a risk weight [...] is assigned" (Art. 325d(3)). In the [sensitivities-based method](sensitivities-based-method.md), [sensitivities](sensitivity.md) are assigned to buckets, netted per [risk factor](risk-factor.md) within each bucket and aggregated with intra-bucket correlations. The bucket results are then aggregated across the buckets of the [risk class](risk-class.md) with inter-bucket correlations (Art. 325f(4) to (8)).

## Buckets per risk class

| Risk class | Buckets | Article |
|---|---|---|
| General interest rate risk | one per currency | 325l(1) and (4) |
| Credit spread risk, non-securitisation | sector buckets 1 to 20, by credit quality and sector, plus listed credit indices | 325m(1), 325ah |
| Credit spread risk, securitisation in the ACTP | same as for non-securitisation (the ACTP table has buckets 1 to 18) | 325n(2), 325ak |
| Credit spread risk, securitisation not in the ACTP | buckets 1 to 25, by seniority, credit quality and tranche sector | 325n(2), 325am |
| Equity | buckets 1 to 13, by market capitalisation, economy and sector, including index buckets 12 and 13 | 325o(1), 325ap |
| Commodity | buckets 1 to 11 (with 3a and 3b), by commodity type | 325p(1), 325as |
| Foreign exchange | one per currency pair, with a single risk factor | 325q(1) |

Details of each table are in [risk weights and correlations](risk-weights-and-correlations-asa.md).

## Assignment rules

- Issuers and tranches are assigned to sectors using a classification commonly used in the market, each to only one bucket. Those that cannot be assigned go to the "other sector" bucket (Art. 325ah(2), 325am(2) and 325ap(4)). Multinational or multi-sector equity issuers go to the bucket of their most material region and sector (Art. 325ap(4)).
- In the "other sector" buckets (bucket 18 of Art. 325ah, bucket 25 of Art. 325am, bucket 11 of Art. 325ap), the delta bucket requirement is the sum of the absolute values of the weighted sensitivities, with no correlation (Art. 325ai(2), 325an(2) and 325aq(5)).
- Index instruments with a single sensitivity go to one bucket if more than 75 % of the constituents would map to it, otherwise to the index bucket (Art. 325i).
- Vega buckets are similar to the delta buckets (Art. 325ax(1)), and curvature uses the delta buckets unless specified otherwise (Art. 325ax(4)).

## Related

- [sensitivities-based method](sensitivities-based-method.md) - aggregation within and across buckets
- [risk class](risk-class.md) - buckets are sub-categories of a risk class
- [sensitivity](sensitivity.md) - sensitivities are assigned to buckets
- [risk weights and correlations](risk-weights-and-correlations-asa.md) - risk weights and correlations per bucket
- [risk factor](risk-factor.md) - risk factor definitions set the buckets

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325d.md]]" - definition, point (3)
- resource: "[[sources/capital-requirements-regulation/crr-article-325f.md]]" - use in the aggregation
- resource: "[[sources/capital-requirements-regulation/crr-article-325i.md]]" - index instruments
- resource: "[[sources/capital-requirements-regulation/crr-article-325l.md]]" - general interest rate buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325m.md]]" - credit spread sector buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325n.md]]" - securitisation buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325o.md]]" - equity buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325p.md]]" - commodity buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325q.md]]" - foreign exchange buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325ah.md]]" - credit spread table, other sector
- resource: "[[sources/capital-requirements-regulation/crr-article-325ai.md]]" - bucket 18
- resource: "[[sources/capital-requirements-regulation/crr-article-325ak.md]]" - ACTP table
- resource: "[[sources/capital-requirements-regulation/crr-article-325am.md]]" - securitisation table, other sector
- resource: "[[sources/capital-requirements-regulation/crr-article-325an.md]]" - bucket 25
- resource: "[[sources/capital-requirements-regulation/crr-article-325ap.md]]" - equity table, other sector
- resource: "[[sources/capital-requirements-regulation/crr-article-325aq.md]]" - bucket 11
- resource: "[[sources/capital-requirements-regulation/crr-article-325as.md]]" - commodity table
- resource: "[[sources/capital-requirements-regulation/crr-article-325ax.md]]" - vega and curvature buckets
