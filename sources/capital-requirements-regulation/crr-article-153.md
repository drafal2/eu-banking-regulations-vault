---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 3"
chapter_name: "Internal Ratings Based Approach"
section: "Section 2"
section_name: "Calculation of risk-weighted exposure amounts"
sub_section: "Sub-section 2"
sub_section_name: "Calculation of risk-weighted exposure amounts for credit risk"
article: "153"
article_title: "Risk-weighted exposure amounts for exposures to central governments and central banks, exposures to regional governments, local authorities and public sector entities, exposures to institutions and exposures to corporates"
description: "CRR Article 153: Risk-weighted exposure amounts for exposures to central governments and central banks, exposures to regional governments, local authorities and public sector entities, exposures to institutions and exposures to corporates"
tags: ["crr", "article", "part-three", "title-ii", "chapter-3", "section-2", "sub-section-2"]
amended_by: ["C2", "M5", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "231-234"
timestamp: 2026-11-06
---

# Article 153 - Risk-weighted exposure amounts for exposures to central governments and central banks, exposures to regional governments, local authorities and public sector entities, exposures to institutions and exposures to corporates

1. Subject to the application of the specific treatments laid down in paragraphs 2 and 4, the risk-weighted exposure amounts for exposures to central governments and central banks, exposures to regional governments, local authorities and public sector entities, exposures to institutions and exposures to corporates shall be calculated according to the following formulae:

$$
\text{Risk} - \text{weighted exposure amount} = RW \cdot \text{exposure value}
$$

where the risk weight RW is defined as

(i) if PD = 0, RW shall be 0;

(ii) if PD = 1, i.e., for defaulted exposures:

— where institutions apply the LGD values set out in Article 161(1), RW shall be 0;

— where institutions use own estimates of LGDs, RW shall be

$$
RW = \max\left\{0;\ 12.5 \cdot \left(LGD - EL_{BE}\right)\right\};
$$

where the expected loss best estimate (hereinafter referred to as ‘$EL_{BE}$ ’) shall be the institution's best estimate of expected loss for the defaulted exposure in accordance with Article 181(1)(h);

(iii) if 0 < PD < 1, then:

$$
RW = \left( LGD \cdot N\left( \frac{1}{\sqrt{1-R}} \cdot G(PD) + \sqrt{\frac{R}{1-R}} \cdot G(0{,}999) \right) - LGD \cdot PD \right) \cdot \frac{1 + (M - 2{,}5) \cdot b}{1 - 1{,}5 \cdot b} \cdot 12{,}5
$$

where:

$N$ = the cumulative distribution function for a standard normal random variable, i.e. N(x) equals the probability that a normal random variable with mean of 0 and variance of 1, is less than or equal to x;

$G$ = the inverse cumulative distribution function for a standard normal random variable, i.e. if x = G(z), x is the value such that N(x) = z;

$R$ = the coefficient of correlation, which is defined as:

$$
R = 0{,}12 \cdot \frac{1 - e^{-50 \cdot PD}}{1 - e^{-50}} + 0{,}24 \cdot \left( 1 - \frac{1 - e^{-50 \cdot PD}}{1 - e^{-50}} \right)
$$

$b$ = the maturity adjustment factor, which is defined as:

$$
b = [ 0{,}11852 - 0{,}05478 \cdot \ln ( PD ) ]^{2} ;
$$

$M$ = the maturity, expressed in years and determined in accordance with Article 162.

2. For exposures to large regulated financial sector entities and to unregulated financial sector entities, the coefficient of correlation R referred to in paragraph 1, point (iii), or paragraph 4, as applicable, shall be multiplied by 1,25 when calculating the risk weights of those exposures.

__________

4. For exposures to companies where the total annual sales for the consolidated group of which the firm is a part is less than EUR 50 million, institutions may use the following correlation formula in paragraph 1 (iii) for the calculation of risk weights for corporate exposures. In this formula S is expressed as total annual sales in millions of euro with EUR 5 million $\leq S \leq$ EUR 50 million. Reported sales of less than EUR 5 million shall be treated as if they were equivalent to EUR 5 million. For purchased receivables the total annual sales shall be the weighted average by individual exposures of the pool.

$$
R = 0.12 \cdot \frac{1 - e^{-50 \cdot PD}}{1 - e^{-50}} + 0.24 \cdot \left( 1 - \frac{1 - e^{-50 \cdot PD}}{1 - e^{-50}} \right) - 0.04 \cdot \left( 1 - \frac{\min\{\max\{5, S\}, 50\} - 5}{45} \right)
$$

Institutions shall substitute total assets of the consolidated group for total annual sales when total annual sales are not a meaningful indicator of firm size and total assets are a more meaningful indicator than total annual sales.

5. For specialised lending exposures in respect of which an institution is not able to estimate PDs or the institutions' PD estimates do not meet the requirements set out in Section 6, the institution shall assign risk weights to these exposures in accordance with Table 1, as follows:

Table 1

|Col1|Col2|Table 1|Col4|Col5|Col6|
|---|---|---|---|---|---|
|Remaining Maturity|Category 1|Category 2|Category 3|Category 4|Category 5|
|Less than 2,5 years|50 %|70 %|115 %|250 %|0 %|
|Equal or more than<br>2,5 years|70 %|90 %|115 %|250 %|0 %|

In assigning risk weights to specialised lending exposures institutions shall take into account the following factors: financial strength, political and legal environment, transaction and/or asset characteristics, strength of the sponsor and developer, including any public private partnership income stream, and security package.

6. For their purchased corporate receivables institutions shall comply with the requirements set out in Article 184. For purchased corporate receivables that comply in addition with the conditions set out in Article 154(5), and where it would be unduly burdensome for an institution to use the risk quantification standards for corporate exposures as set out in Section 6 for these receivables, the risk quantification standards for retail exposures as set out in Section 6 may be used.

7. For purchased corporate receivables, refundable purchase price discounts, collaterals or partial guarantees that provide first loss protection for default losses, dilution losses, or both, may be treated as a first loss protection by the purchaser of the receivables or by the beneficiary of the collateral or of the partial guarantee in accordance with Subsections 2 and 3 of Section 3 of Chapter 5. The seller providing the refundable purchase price discount and the provider of a collateral or a partial guarantee shall treat those as an exposure to a first loss position in accordance with Subsections 2 and 3 of Section 3 of Chapter 5.

8. Where an institution provides credit protection for a number of exposures subject to the condition that the nth default among the exposures shall trigger payment and that this credit event shall terminate the contract, the risk weights of the exposures included in the basket will be aggregated, excluding n-1 exposures, where the sum of the expected loss amount multiplied by 12,5 and the risk-weighted exposure amount shall not exceed the nominal amount of the protection provided by the credit derivative multiplied by 12,5. The n-1 exposures to be excluded from the aggregation shall be determined on the basis that they shall include those exposures each of which produces a lower risk-weighted exposure amount than the risk-weighted exposure amount of any of the exposures included in the aggregation. A 1 250 % risk weight shall apply to positions in a basket for which an institution cannot determine the risk-weight under the IRB Approach.

9. EBA shall develop draft regulatory technical standards to specify how institutions are to take into account the factors referred to in paragraph 5, second subparagraph, when assigning risk weights to specialised lending exposures.

EBA shall submit those draft regulatory technical standards to the Commission by 10 July 2026.

Power is delegated to the Commission to supplement this Regulation by adopting the regulatory technical standards referred to in the first subparagraph of this paragraph in accordance with Articles 10 to 14 of Regulation (EU) No 1093/2010.
