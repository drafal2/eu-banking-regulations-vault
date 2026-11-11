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
article: "279a"
article_title: "Supervisory delta"
description: "CRR Article 279a: Supervisory delta"
tags: ["crr", "article", "part-three", "title-ii", "chapter-6", "section-3"]
amended_by: ["C7", "M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "396-399"
timestamp: 2026-11-11
---

# Article 279a - Supervisory delta

1. Institutions shall calculate the supervisory delta as follows:

(a) for call and put options that entitle the option buyer to purchase or sell an underlying instrument at a positive price on a single or multiple dates in the future, except where those options are mapped to the interest rate risk or commodity risk category, institutions shall use the following formula:

$$
\delta = \text{sign} \cdot N\left( \text{type} \cdot \frac{\ln(P/K) + 0{,}5 \cdot \sigma^{2} \cdot T}{\sigma \cdot \sqrt{T}} \right)
$$

where:

$\delta$ = the supervisory delta;

$\text{sign} = -1$ where the transaction is a sold call option or a bought put option;

$\text{sign} = +1$ where the transaction is a bought call option or sold put option;

$\text{type} = -1$ where the transaction is a put option;

$\text{type} = +1$ where the transaction is a call option;

$N (x)$ = the cumulative distribution function for a standard normal random variable meaning the probability that a normal random variable with mean zero and variance of one is less than or equal to x;

$P$ = the spot or forward price of the underlying instrument of the option; for options the cash flows of which depend on an average value of the price of the underlying instrument, P shall be equal to the average value at the calculation date;

$K$ = the strike price of the option;

$T$ = the period between the expiry date of the option ($T_{\exp}$) and the reporting date; for options which can be exercised at one future date only, $T_{\exp}$ is equal to that date; for options which can be exercised at multiple future dates, $T_{\exp}$ is equal to the latest of those dates; T shall be expressed in years using the relevant business day convention; and

$\sigma$ = the supervisory volatility of the option determined in accordance with Table 1 on the basis of the risk category of the transaction and the nature of the underlying instrument of the option.

Table 1

|Col1|Table 1|Col3|
|---|---|---|
|Risk category|Underlying instrument|Supervisory<br>volatility|
|Foreign exchange|All|15 %|
|Credit|Single-name instrument|100 %|
|Credit|Multiple-names instrument|80 %|
|Equity|Single-name instrument|120 %|
|Equity|Multiple-names instrument|75 %|
|Commodity|Electricity|150 %|
|Commodity|Other commodities (excluding electricity)|70 %|
|Others|All|150 %|

Institutions using the forward price of the underlying instrument of an option shall ensure that:

(i) the forward price is consistent with the characteristics of the option;

(ii) the forward price is calculated using a relevant interest rate prevailing at the reporting date;

(iii) the forward price integrates the expected cash flows of the underlying instrument before the expiry of the option;

(b) for tranches of a synthetic securitisation and a nth-to-default credit derivative, institutions shall use the following formula:

$$
\delta = \text{sign} \cdot \frac{15}{(1 + 14 \cdot A) \cdot (1 + 14 \cdot D)}
$$

where:

$$
\text{sign} = \begin{cases} +1 & \text{where credit protection has been obtained through the transaction} \\ -1 & \text{where credit protection has been provided through the transaction} \end{cases}
$$

$A$ = the attachment point of the tranche; for a nth-to-default credit derivative transaction based on reference entities k, $A = (n - 1) / k; \text{and}$

$D$ = the detachment point of the tranche; for a nth-to-default credit derivative transaction based on reference entities k, D = n/k;

(c) for transactions not referred to in point (a) or (b), institutions shall use the following supervisory delta:

$$
\delta = \begin{cases} +1 & \text{if the transaction is a long position in the primary risk driver or in the most material risk driver in the given risk category} \\ -1 & \text{if the transaction is a short position in the primary risk driver or in the most material risk driver in the given risk category} \end{cases}
$$

2. For the purposes of this Section, a long position in the primary risk driver or in the most material risk driver in the given risk category for transactions referred to in Article 277(3) means that the market value of the transaction increases when the value of that risk driver increases and a short position in the primary risk driver or in the most material risk driver in the given risk category for transactions referred to in Article 277(3) means that the market value of the transaction decreases when the value of that risk driver increases.

3. EBA shall develop draft regulatory technical standards to specify:

(a) in accordance with international regulatory developments, the formulae that institutions shall use to calculate the supervisory delta of call and put options mapped to the interest rate risk or commodity risk category compatible with market conditions in which interest rates or commodity prices may be negative and the supervisory volatility that is suitable for those formulae;

(b) the method for determining whether a transaction is a long or short position in the primary risk driver or in the most material risk driver in the given risk category for transactions referred to in Article 277(3).

EBA shall submit those draft regulatory technical standards to the Commission by 10 July 2025.

Power is delegated to the Commission to supplement this Regulation by adopting the regulatory technical standards referred to in the first subparagraph in accordance with Articles 10 to 14 of Regulation (EU) No 1093/2010.
