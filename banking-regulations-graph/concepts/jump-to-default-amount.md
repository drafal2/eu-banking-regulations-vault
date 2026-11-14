---
title: "Jump-to-default amount"
description: "Estimated loss or gain from the default of an obligor on a position, gross per exposure and net after offsetting, the input to the default risk charge"
aliases: ["JTD", "gross JTD amount", "net JTD amount", "gross jump-to-default amount", "net jump-to-default amount"]
tags: ["concept", "tier-3", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Jump-to-default amount

A jump-to-default (JTD) amount is the estimated size of the loss or gain that the default of an obligor would produce on a position. It is the input to the [default risk charge](default-risk-charge.md) of the alternative standardised approach (Art. 325v(1)):

- the **gross JTD amount** is "the estimated size of the loss or gain that the default of the obligor would produce for a specific exposure";
- the **net JTD amount** is "the estimated size of the loss or gain that an institution would incur due to the default of an obligor, after offsetting between gross JTD amounts has taken place".

For traded non-securitisation credit and equity derivatives, JTD amounts are determined per constituent with a look-through approach (Art. 325v(3)).

## Gross JTD for non-securitisations

For debt instruments (Art. 325w(1) and (2)):

$$
JTD_{\text{long}} = \max \{ LGD V_{\text{notional}} + P \& L_{\text{long}} + \text{Adjustment}_{\text{long}} ; 0 \}
$$

$$
JTD_{\text{short}} = \min \{ LGD V_{\text{notional}} + P \& L_{\text{short}} + \text{Adjustment}_{\text{short}} ; 0 \}
$$

For equity instruments (Art. 325w(5)):

$$
JTD_{\text{long}} = \max \{ LGD \cdot V_{\text{notional}} + P \& L_{\text{long}} + \text{Adjustment}_{\text{long}} ; 0 \}
$$

$$
JTD_{\text{short}} = \min \{ LGD \cdot V_{\text{notional}} + P \& L_{\text{short}} + \text{Adjustment}_{\text{short}} ; 0 \}
$$

where:

- $V_{\text{notional}}$ is the notional amount of the instrument, entering with a negative sign for short exposures. For a bond it is the face value. For a sold put option on a bond it is the option's notional, and for a bought call option on a bond it is 0 (Art. 325w(4)). For cash equity it is the fair value of the equity (Art. 325w(5)).
- $P \& L$ adjusts for gains or losses already accounted for through changes in the fair value of the instrument (gains positive, losses negative).
- $\text{Adjustment}$ applies to derivatives: the amount by which the structure of the derivative increases or reduces the loss (long) or gain (short) in the event of default, relative to the full loss on the underlying.
- LGD ("loss given default", the loss given default of the obligor on an instrument expressed as a share of its notional amount, Art. 325v(1), point (e)) is set at 100 % for non-senior debt, 75 % for senior debt, 25 % for covered bonds referred to in Art. 129 (Art. 325w(3)) and 100 % for equity (Art. 325w(6)).

Where a derivative's pay-off on default is not related to the notional or LGD of an instrument of the obligor, alternative methodologies are used. EBA develops draft regulatory technical standards on these and on the P&L and adjustment terms (Art. 325w(7) and (8)).

## Net JTD for non-securitisations

Net JTD amounts are obtained by offsetting gross JTD amounts of short and long exposures to the same obligor, where the short exposures have the same or lower seniority than the long exposures (Art. 325x(1)).

- Offsetting is full where all offsetting exposures have maturities of one year or more. Where at least one has a shorter maturity, the JTD amount of each such exposure is multiplied by the ratio of its maturity to one year (Art. 325x(2)).
- Without offsetting, gross JTD amounts with maturities below one year are scaled the same way, with a floor of three months (Art. 325x(3)).
- The maturity of a derivative contract is used, not that of its underlying. Cash equity gets a maturity of one year or three months, at the institution's discretion (Art. 325x(4)).
- The net JTD of a derivative hedged with its cash underlying is zero where both legs can be closed out at the expiry of the first-to-mature leg with no exposure to default risk (Art. 325x(5)).

## Securitisations not included in the ACTP

The gross JTD amount is the market value of the securitisation exposure, or its fair value if no market value is available (Art. 325z(1)). Offsetting is only possible between exposures with the same underlying asset pool and the same tranche, even where attachment and detachment points coincide across pools. Exposures that can be perfectly replicated by decomposing or combining other exposures, except for maturity, may be used for offsetting. The maturity rules of Art. 325x apply, using the maturities of the tranches (Art. 325z(2) to (5)).

## ACTP

In the [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md), gross JTD amounts of securitisation and non-securitisation exposures are their market value, or fair value if no market value is available (Art. 325ac(2)). Nth-to-default products are treated as tranches with $\text{attachment point} = (N - 1) / \text{Total Names}$ and $\text{detachment point} = N / \text{Total Names}$ (Art. 325ac(3)). Offsetting is only possible between exposures that are otherwise identical except for maturity, across maturities within the same index family, series and tranche, and by replication or decomposition. Decomposition is not allowed for resecuritisations or derivatives on securitisations, and different tranches, series or index families may not offset each other (Art. 325ac(4)).

## Related

- [default risk charge](default-risk-charge.md) - weighted net JTD amounts are aggregated into the charge
- [alternative correlation trading portfolio](alternative-correlation-trading-portfolio.md) - own JTD rules

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325v.md]]" - definitions, look-through
- resource: "[[sources/capital-requirements-regulation/crr-article-325w.md]]" - gross JTD
- resource: "[[sources/capital-requirements-regulation/crr-article-325x.md]]" - net JTD
- resource: "[[sources/capital-requirements-regulation/crr-article-325z.md]]" - securitisations not in the ACTP
- resource: "[[sources/capital-requirements-regulation/crr-article-325ac.md]]" - ACTP
