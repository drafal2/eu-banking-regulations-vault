---
title: "Residual risk add-on"
description: "Component of the alternative standardised approach: a notional-based charge for instruments with exotic underlyings or other residual risks"
aliases: ["RRAO", "own funds requirements for residual risks"]
tags: ["concept", "tier-2", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Residual risk add-on

The residual risk add-on (in the CRR: the own funds requirements for residual risks) is the component of the [alternative standardised approach](alternative-standardised-approach.md) that adds a simple charge for risks the [sensitivities-based method](sensitivities-based-method.md) and the default risk charge do not capture. It is a percentage of the gross notional amount of the instruments concerned.

## Instruments in scope

An instrument is exposed to residual risks if it meets either condition (Art. 325u(2)):

- it references an **exotic underlying**: an underlying exposure not in the scope of the delta, vega or curvature treatments of the sensitivities-based method or of the own funds requirements for the default risk;
- it bears **other residual risks**: an instrument subject to vega and curvature risk whose pay-offs cannot be replicated as a finite linear combination of plain-vanilla options with a single underlying equity price, commodity price, exchange rate, bond price, credit default swap price or interest rate swap; or a position in the [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md), not counting the hedges included under Art. 325(8).

Other articles also send instruments to the add-on: index and multi-underlying instruments bearing other residual risks (Art. 325i(6)), options without a maturity, and options without a strike or barrier or with multiple strikes or barriers (Art. 325s(2) and (3)).

## Calculation

The add-on is the sum of the gross notional amounts of the instruments, multiplied by (Art. 325u(3)):

- 1,0 % for instruments with an exotic underlying;
- 0,1 % for instruments bearing other residual risks.

## Exemptions

The add-on does not apply to an instrument that (Art. 325u(4)):

- is listed on a recognised exchange;
- is eligible for central clearing under Regulation (EU) No 648/2012;
- perfectly offsets the market risk of another trading book position, in which case both positions are exempted.

Until 31 December 2032, with the permission of the competent authority, the add-on also does not apply to instruments that aim solely to hedge the market risk of trading book positions that attract the add-on and that bear the same type of residual risks. The institution reports the add-on it would have calculated for those instruments (Art. 325u(4a)).

## Regulatory technical standards

EBA specifies what an exotic underlying is and which instruments bear residual risks, examining whether longevity risk, weather, natural disasters and future realised volatility should be exotic underlyings (Art. 325u(5)). EBA also specifies the criteria for the hedging derogation of paragraph 4a (Art. 325u(6)), and reports on its impact by 31 December 2029 (Art. 325u(7)).

## Related

- [alternative standardised approach](alternative-standardised-approach.md) - parent approach
- [sensitivities-based method](sensitivities-based-method.md) - the add-on covers risks outside its scope
- [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) - its positions bear other residual risks

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325u.md]]" - scope, calculation, exemptions
- resource: "[[sources/capital-requirements-regulation/crr-article-325i.md]]" - index instruments with residual risks
- resource: "[[sources/capital-requirements-regulation/crr-article-325s.md]]" - options without maturity, strike or barrier
