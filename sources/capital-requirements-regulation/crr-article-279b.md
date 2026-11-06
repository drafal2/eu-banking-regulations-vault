---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 6"
chapter_name: "Counterparty credit risk"
section: "Section 3"
section_name: "Standardised approach for counterparty credit risk"
article: "279b"
article_title: "Adjusted notional amount"
description: "CRR Article 279b: Adjusted notional amount"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "399-401"
timestamp: 2026-11-06
---

# Article 279b - Adjusted notional amount

1. Institutions shall calculate the adjusted notional amount as follows:

(a) for transactions mapped to the interest rate risk category or the credit risk category, institutions shall calculate the adjusted notional amount as the product of the notional amount of the derivative contract and the supervisory duration factor, which shall be calculated as follows:

$$
\text{supervisory duration factor} = \max\left\{ \frac{\exp(-R \cdot S) - \exp(-R \cdot E)}{R};\ 10/OneBusinessYear \right\}
$$

where:

$R$ = the supervisory discount rate; R = 5 %;

$S$ = the period between the start date of a transaction and the reporting date, which shall be expressed in years using the relevant business day convention;

$E$ = the period between the end date of a transaction and the reporting date, which shall be expressed in years using the relevant business day convention; and $OneBusinessYear$ = one year expressed in business days using the relevant business day convention.

The start date of a transaction is the earliest date at which at least a contractual payment under the transaction, to or from the institution, is either fixed or exchanged, other than payments related to the exchange of collateral in a margin agreement. Where the transaction has already been fixing or making payments at the reporting date, the start date of a transaction shall be equal to 0.

Where a transaction involves one or more contractual future dates on which the institution or the counterparty may decide to terminate the transaction prior to its contractual maturity, the start date of a transaction shall be equal to the earliest of the following:

(i) the date or the earliest of the multiple future dates at which the institution or the counterparty may decide to terminate the transaction earlier than its contractual maturity;

(ii) the date at which a transaction starts fixing or making payments, other than payments related to the exchange of collateral in a margin agreement.

Where a transaction has a financial instrument as the underlying instrument that may give rise to contractual obligations additional to those of the transaction, the start date of a transaction shall be determined on the basis of the earliest date at which the underlying instrument starts fixing or making payments.

The end date of a transaction is the latest date at which a contractual payment under the transaction, to or from the institution, is or may be exchanged.

Where a transaction has a financial instrument as an underlying instrument that may give rise to contractual obligations additional to those of the transaction, the end date of a transaction shall be determined on the basis of the last contractual payment of the underlying instrument of the transaction.

Where a transaction is structured to settle an outstanding exposure following specified payment dates and where the terms are reset so that the market value of the transaction is zero on those specified dates, the settlement of the outstanding exposure at those specified dates is considered a contractual payment under the same transaction;

(b) for transactions mapped to the foreign exchange risk category, institutions shall calculate the adjusted notional amount as follows:

(i) where the transaction consists of one payment leg, the adjusted notional amount shall be the notional amount of the derivative contract;

(ii) where the transaction consists of two payment legs and the notional amount of one payment leg is denominated in the institution's reporting currency, the adjusted notional amount shall be the notional amount of the other payment leg;

(iii) where the transaction consists of two payment legs and the notional amount of each payment leg is denominated in a currency other than the institution's reporting currency, the adjusted notional amount shall be the largest of the notional amounts of the two payment legs after those amounts have been converted into the institution's reporting currency at the prevailing spot exchange rate;

(c) for transactions mapped to the equity risk category or commodity risk category, institutions shall calculate the adjusted notional amount as the product of the market price of one unit of the underlying instrument of the transaction and the number of units in the underlying instrument referenced by the transaction; where a transaction mapped to the equity risk category or commodity risk category is contractually expressed as a notional amount, institutions shall use the notional amount of the transaction rather than the number of units in the underlying instrument as the adjusted notional amount;

(d) for transactions mapped to the other risks category, institutions shall calculate the adjusted notional amount on the basis of the most appropriate method among the methods set out in points (a), (b) and (c), depending on the nature and characteristics of the underlying instrument of the transaction.

2. Institutions shall determine the notional amount or number of units of the underlying instrument for the purpose of calculating the adjusted notional amount of a transaction referred to in paragraph 1 as follows:

(a) where the notional amount or the number of units of the underlying instrument of a transaction is not fixed until its contractual maturity:

(i) for deterministic notional amounts and numbers of units of the underlying instrument, the notional amount shall be the weighted average of all the deterministic values of notional amounts or number of units of the underlying instrument, as applicable, until the contractual maturity of the transaction, where the weights are the proportion of the time period during which each value of notional amount applies;

(ii) for stochastic notional amounts and numbers of units of the underlying instrument, the notional amount shall be the amount determined by fixing current market values within the formula for calculating the future market values;

(b) for contracts with multiple exchanges of the notional amount, the notional amount shall be multiplied by the number of remaining payments still to be made in accordance with the contracts;

(c) for contracts that provide for a multiplication of the cash-flow payments or a multiplication of the underlying of the derivative contract, the notional amount shall be adjusted by an institution to take into account the effects of the multiplication on the risk structure of those contracts.

3. Institutions shall convert the adjusted notional amount of a transaction into their reporting currency at the prevailing spot exchange rate where the adjusted notional amount is calculated under this Article from a contractual notional amount or a market price of the number of units of the underlying instrument denominated in another currency.
