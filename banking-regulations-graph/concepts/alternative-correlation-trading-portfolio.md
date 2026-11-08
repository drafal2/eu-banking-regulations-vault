---
title: "Alternative correlation trading portfolio"
description: "Portfolio of securitisation positions and nth-to-default credit derivatives on liquid single names, with its own market risk treatment"
aliases: ["ACTP"]
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Alternative correlation trading portfolio

The alternative correlation trading portfolio (ACTP) is a defined set of trading book securitisation positions and nth-to-default credit derivatives whose underlyings are liquid single names or indices of them, together with their hedges. Under [market risk](market-risk.md) rules it gets its own treatment, separate from other securitisations.

## What goes into the ACTP

Securitisation positions and nth-to-default credit derivatives are included if they meet all of these criteria (Art. 325(6)):

- they are not re-securitisation positions, options on a securitisation tranche, or other derivatives of securitisation exposures that do not give a pro-rata share in the proceeds of a tranche;
- all their underlying instruments are single-name instruments (including single-name credit derivatives) with a liquid two-way market, or commonly-traded indices based on them.

A two-way market exists where there are independent bona fide offers to buy and sell, so that a price reasonably related to the last sales price or current bona fide competitive bid and offer quotations can be determined within one day and settled at that price within a relatively short time conforming to trade custom (Art. 325(6)).

Excluded are positions with underlyings assigned to the exposure classes of Art. 112, points (h) or (i), and claims on a special purpose entity collateralised by a position that would itself not be eligible (Art. 325(7)). Other positions may be included if they hedge positions in the portfolio and have a liquid two-way market (Art. 325(8)).

## Treatment

- The [alternative internal model approach](alternative-internal-model-approach.md) may not be used for it (Art. 325(5)).
- In the sensitivities-based method, credit spread risk for securitisations included in the ACTP is its own [risk class](risk-class.md) (Art. 325d(1)). Its delta risk factors are the credit spreads of the issuers of the underlying exposures, and its buckets are the same as those for non-securitisation credit spread risk (Art. 325n(2) and (3)). Risk weights and correlations are set in Art. 325ak and 325al (see [risk weights and correlations](risk-weights-and-correlations-asa.md)).
- A position in an index included in the ACTP gets a single sensitivity to the index. Netting with single-name instruments is not allowed (Art. 325i(1)).
- No vega risk is calculated for ACTP securitisation tranches without an implied volatility. Delta and curvature risk are still calculated (Art. 325s(4)).
- ACTP positions, other than the hedges included under Art. 325(8), attract the [residual risk add-on](residual-risk-add-on.md) at 0,1 % (Art. 325u(2) and (3)).
- The ACTP has its own [default risk charge](default-risk-charge.md), with no diversification benefit against the other default risk components (Art. 325ab), and its own [jump-to-default](jump-to-default-amount.md) offsetting rules (Art. 325ac).

## Related

- [market risk](market-risk.md) - defined in the market risk framework
- [alternative internal model approach](alternative-internal-model-approach.md) - not allowed for the ACTP
- [default risk charge](default-risk-charge.md) - separate ACTP component
- [residual risk add-on](residual-risk-add-on.md) - applies to ACTP positions
- [jump-to-default amount](jump-to-default-amount.md) - ACTP JTD rules
- [risk class](risk-class.md) - ACTP credit spread risk is a risk class
- [risk weights and correlations](risk-weights-and-correlations-asa.md) - ACTP credit spread parameters

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325.md]]" - composition, exclusion from internal models
- resource: "[[sources/capital-requirements-regulation/crr-article-325d.md]]" - ACTP CSR risk class
- resource: "[[sources/capital-requirements-regulation/crr-article-325i.md]]" - index positions
- resource: "[[sources/capital-requirements-regulation/crr-article-325n.md]]" - risk factors and buckets
- resource: "[[sources/capital-requirements-regulation/crr-article-325s.md]]" - vega for tranches without implied volatility
- resource: "[[sources/capital-requirements-regulation/crr-article-325u.md]]" - residual risk add-on
- resource: "[[sources/capital-requirements-regulation/crr-article-325ab.md]]" - default risk scope
- resource: "[[sources/capital-requirements-regulation/crr-article-325ac.md]]" - JTD amounts
- resource: "[[sources/capital-requirements-regulation/crr-article-325ad.md]]" - default risk calculation
