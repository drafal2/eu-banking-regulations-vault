---
title: "Risk weights and correlations (alternative standardised approach)"
description: "Overview of the regulatory risk weights and intra- and inter-bucket correlations used by the sensitivities-based method, per risk class"
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Risk weights and correlations (alternative standardised approach)

The [sensitivities-based method](sensitivities-based-method.md) turns net [sensitivities](sensitivity.md) into weighted sensitivities with prescribed **risk weights** $RW_{k}$, then aggregates them with prescribed **intra-bucket correlations** $\rho_{kl}$ (between risk factors in the same [bucket](bucket.md)) and **inter-bucket correlations** $\gamma_{bc}$ (between buckets of the same [risk class](risk-class.md)). CRR Part Three, Title IV, Chapter 1a, Section 6 (Art. 325ae to 325ay) sets them per risk class. This note gives an overview. The full tables are in the source articles.

These are the "medium" values. The method also recalculates with high and low correlation scenarios derived from them (Art. 325h).

## General interest rate risk

Risk weights for risk-free rates, for currencies outside the most liquid currency sub-category of Art. 325bd(7), point (b) (Art. 325ae(1)):

| Bucket | Maturity | Risk weight |
|---|---|---|
| 1 | 0,25 years | 1,7 % |
| 2 | 0,5 years | 1,7 % |
| 3 | 1 year | 1,6 % |
| 4 | 2 years | 1,3 % |
| 5 | 3 years | 1,2 % |
| 6 | 5 years | 1,1 % |
| 7 | 10 years | 1,1 % |
| 8 | 15 years | 1,1 % |
| 9 | 20 years | 1,1 % |
| 10 | 30 years | 1,1 % |

- Inflation and cross-currency basis risk factors: 1,6 % (Art. 325ae(2)).
- For the most liquid currencies and the institution's domestic currency, these risk weights are divided by $\sqrt{2}$ (Art. 325ae(3)).

Intra-bucket correlations (Art. 325af):

- same maturity, different curves: 99,90 %;
- same curve, different maturities:

$$
\max\left[ e^{\left(-\theta \cdot \frac{|T_{k} - T_{l}|}{\min\{T_{k};\ T_{l}\}}\right)};\ 40\,\% \right]
$$

with $\theta = 3\,\%$ and $T_{k}$, $T_{l}$ the maturities;
- different curves and different maturities: the formula above multiplied by 99,90 %;
- with inflation risk factors: 40 %;
- cross-currency basis with any general interest rate risk factor, including another cross-currency basis: 0 %.

Inter-bucket correlation $\gamma_{bc}$: 50 %, or 80 % between the euro and a currency referred to in Art. 325av(3) (Art. 325ag).

## Credit spread risk, non-securitisation

- Risk weights per bucket (Art. 325ah, Table 4), the same for all maturities. They range from 0,5 % (bucket 1, central governments of Member States, and bucket 2, third-country central governments, multilateral development banks and international organisations at credit quality step 1 to 3) to 12,0 % (bucket 13, financial sector entities at credit quality step 4 to 6 or unrated, and bucket 18, "other sector"). Buckets 19 and 20 are listed credit indices, at 1,5 % (mostly investment grade constituents) and 5 % (mostly non-investment grade or unrated). Credit quality follows the standardised approach for credit risk. An unrated covered bond of an issuer at credit quality step 1 to 3 may go to bucket 4.
- Intra-bucket correlation (Art. 325ai):

$$
\rho_{kl} = \rho_{kl}^{( \text{name} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

with $\rho_{kl}^{(\text{name})}$ equal to 1 for the same name, 35 % for different names in buckets 1 to 18 and otherwise 80 %; $\rho_{kl}^{(\text{tenor})}$ equal to 1 for the same vertex, otherwise 65 %; $\rho_{kl}^{(\text{basis})}$ equal to 1 for the same curve, otherwise 99,90 %. Bucket 18 uses the sum of absolute weighted sensitivities:

$$
K_{b(\text{bucket } 18)} = \sum_{k} \left| WS_{k} \right|
$$

- Inter-bucket correlation (Art. 325aj):

$$
\gamma_{bc} = \gamma_{bc}^{( \text{rating} )} \cdot \gamma_{bc}^{( \text{sector} )}
$$

with $\gamma_{bc}^{(\text{rating})}$ equal to 1 for buckets of the same credit quality category, otherwise 50 % (with special rules for buckets 18, 19 and 20), and $\gamma_{bc}^{(\text{sector})}$ equal to 1 for the same sector, otherwise taken from Table 5 of Art. 325aj.

## Credit spread risk, securitisation in the ACTP

- Risk weights per bucket (Art. 325ak, Table 6), the same for all maturities, from 2,0 % to 16,0 % across buckets 1 to 18.
- Correlations as for non-securitisation (Art. 325ai and 325aj), except that $\rho_{kl}^{(\text{basis})}$ is 99,00 % for different curves (Art. 325al). See [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md).

## Credit spread risk, securitisation not in the ACTP

- Risk weights per bucket (Art. 325am, Table 7), the same for all maturities, from 0,8 % to 3,5 % across buckets 1 to 25. Buckets combine seniority and credit quality (under the External Ratings Based Approach) with tranche sectors (RMBS prime, mid-prime and sub-prime, CMBS, ABS student loans, credit cards and auto, CLO non-ACTP). Bucket 25 is "other sector".
- Intra-bucket correlation (Art. 325an):

$$
\rho_{kl} = \rho_{kl}^{( \text{tranche} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

with $\rho_{kl}^{(\text{tranche})}$ equal to 1 for the same tranche (more than 80 % overlap in notional terms), otherwise 40 %; $\rho_{kl}^{(\text{tenor})}$ equal to 1 for the same vertex, otherwise 80 %; $\rho_{kl}^{(\text{basis})}$ equal to 1 for the same curve, otherwise 99,90 %. Bucket 25 uses the sum of absolute weighted sensitivities:

$$
K_{b(\text{bucket } 25)} = \sum_{k} \left| WS_{k} \right|
$$

- Inter-bucket correlation $\gamma_{bc}$: 0 %. Bucket 25 is added to the risk class total with no diversification or hedging effects (Art. 325ao).

## Equity risk

- Risk weights per bucket (Art. 325ap, Table 8), by market capitalisation (large or small), economy (emerging market or advanced) and sector. For equity spot prices they range from 15 % (bucket 12, large market cap advanced economy indices) to 70 % (bucket 9, small cap emerging market, and bucket 11, other sector). Each repo rate risk weight is one hundredth of the spot price risk weight of the same bucket (for example 0,55 % against 55 %). Small and large market capitalisation are specified in the regulatory technical standards of Art. 325bd(7). EBA specifies emerging market and advanced economy.
- Intra-bucket correlations (Art. 325aq): 99,90 % between spot price and repo rate of the same issuer. Between spot prices: 15 % (large cap, emerging, buckets 1 to 4), 25 % (large cap, advanced, buckets 5 to 8), 7,5 % (small cap, emerging, bucket 9), 12,5 % (small cap, advanced, bucket 10) and 80 % (index buckets 12 and 13). Repo rates use the same values. Spot price against repo rate of different issuers uses those values times 99,90 %. Bucket 11 uses the sum of absolute weighted sensitivities:

$$
K_{b(\text{bucket } 11)} = \sum_{k} \left| WS_{k} \right|
$$

- Inter-bucket correlations (Art. 325ar): 15 % between buckets 1 to 10, 0 % with bucket 11, 75 % between buckets 12 and 13, 45 % otherwise.

## Commodity risk

Risk weights (Art. 325as, Table 9):

| Bucket | Bucket name | Risk weight |
|---|---|---|
| 1 | Energy - solid combustibles | 30 % |
| 2 | Energy - liquid combustibles | 35 % |
| 3 | Energy - electricity | 60 % |
| 3a | Energy - EU ETS carbon trading | 40 % |
| 3b | Energy - non-EU ETS carbon trading | 60 % |
| 4 | Freight | 80 % |
| 5 | Metals - non-precious | 40 % |
| 6 | Gaseous combustibles | 45 % |
| 7 | Precious metals (including gold) | 20 % |
| 8 | Grains and oilseed | 35 % |
| 9 | Livestock and dairy | 25 % |
| 10 | Softs and other agricultural commodities | 35 % |
| 11 | Other commodities | 50 % |

Intra-bucket correlation (Art. 325at):

$$
\rho_{kl} = \rho_{kl}^{( \text{commodity} )} \cdot \rho_{kl}^{( \text{tenor} )} \cdot \rho_{kl}^{( \text{basis} )}
$$

with $\rho_{kl}^{(\text{commodity})}$ equal to 1 for the same commodity, otherwise the bucket value of Table 10 (from 15 % for livestock and dairy and other commodities to 95 % for liquid combustibles); $\rho_{kl}^{(\text{tenor})}$ equal to 1 for the same vertex, otherwise 99 %; $\rho_{kl}^{(\text{basis})}$ equal to 1 for the same delivery location, otherwise 99,90 %. Two commodities are distinct where two market contracts differ only by the commodity delivered. Electricity generated in different regions or delivered at different periods, and freight with a different route or week of delivery, are distinct risk factors.

Inter-bucket correlations (Art. 325au): 20 % between buckets 1 to 10, 0 % with bucket 11.

## Foreign exchange risk

- Risk weight 15 % for all foreign exchange risk factors (Art. 325av(1)).
- For currency pairs of the euro and an ERM II currency: 15 % divided by 3, or the maximum fluctuation of a narrower agreed band (Art. 325av(2) and (3)).
- For the most liquid currency pairs sub-category of Art. 325bd(7), point (c): 15 % divided by $\sqrt{2}$ (Art. 325av(4)).
- With permission, 15 % divided by 2 for a pair of the euro and a non-euro Member State currency that has been constant for three years with a zero bid/ask spread (Art. 325av(5)).
- Uniform correlation $\gamma_{bc}$ of 60 % (Art. 325aw).

## Vega and curvature

Vega risk weights per risk class (Art. 325ax(2)):

| Risk class | Risk weight |
|---|---|
| GIRR | 100 % |
| CSR non-securitisations | 100 % |
| CSR securitisations (ACTP) | 100 % |
| CSR securitisations (non-ACTP) | 100 % |
| Equity (large cap and indices) | 77,78 % |
| Equity (small cap and other sector) | 100 % |
| Commodity | 100 % |
| Foreign exchange | 100 % |

Vega intra-bucket correlation for general interest rate risk (Art. 325ay(1)):

$$
\rho_{kl} = \min\left\{ \rho_{kl}^{(\text{option maturity})} \cdot \rho_{kl}^{(\text{underlying maturity})};\ 1 \right\}
$$

where $\rho_{kl}^{(\text{option maturity})}$ = $e^{-\alpha \cdot \frac{|T_{k} - T_{l}|}{\min\{T_{k};\ T_{l}\}}}$ with $T_{k}$, $T_{l}$ the option maturities, $\rho_{kl}^{(\text{underlying maturity})}$ = $e^{-\alpha \cdot \frac{|T_{k}^{U} - T_{l}^{U}|}{\min\{T_{k}^{U};\ T_{l}^{U}\}}}$ with $T_{k}^{U}$, $T_{l}^{U}$ the underlying maturities minus the option maturities, and $\alpha$ = 1 %.

For the other risk classes (Art. 325ay(2)):

$$
\rho_{kl} = \min\left\{ \rho_{kl}^{(DELTA)} \cdot \rho_{kl}^{(\text{option maturity})};\ 1 \right\}
$$

with $\rho_{kl}^{(DELTA)}$ the delta intra-bucket correlation of the bucket. Vega inter-bucket correlations are the delta $\gamma_{bc}$ (Art. 325ay(3)).

For [curvature risk](curvature-risk.md), risk weights are relative shifts equal to the delta risk weights (foreign exchange and equity), or a parallel shift of the curve based on the highest delta risk weight of the bucket (general interest rate, credit spread, commodity) (Art. 325ax(5) and (6)). Curvature correlations are the squares of the delta correlations (Art. 325ay(5)).

## Related

- [sensitivities-based method](sensitivities-based-method.md) - uses these parameters
- [risk class](risk-class.md) - parameters are set per risk class
- [bucket](bucket.md) - risk weights and correlations per bucket
- [curvature risk](curvature-risk.md) - curvature risk weights and correlations derive from delta
- [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) - ACTP credit spread parameters

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325ae.md]]" - GIRR risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325af.md]]" - GIRR intra-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ag.md]]" - GIRR inter-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ah.md]]" - CSR non-securitisation risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325ai.md]]" - CSR non-securitisation intra-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325aj.md]]" - CSR non-securitisation inter-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ak.md]]" - CSR ACTP risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325al.md]]" - CSR ACTP correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325am.md]]" - CSR non-ACTP risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325an.md]]" - CSR non-ACTP intra-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ao.md]]" - CSR non-ACTP inter-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ap.md]]" - equity risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325aq.md]]" - equity intra-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ar.md]]" - equity inter-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325as.md]]" - commodity risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325at.md]]" - commodity intra-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325au.md]]" - commodity inter-bucket correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325av.md]]" - foreign exchange risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325aw.md]]" - foreign exchange correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325ax.md]]" - vega and curvature risk weights
- resource: "[[sources/capital-requirements-regulation/crr-article-325ay.md]]" - vega and curvature correlations
- resource: "[[sources/capital-requirements-regulation/crr-article-325h.md]]" - correlation scenarios
