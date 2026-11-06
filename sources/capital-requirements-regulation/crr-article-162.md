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
section: "Section 4"
section_name: "PD, LGD and maturity"
sub_section: "Sub-section 1"
sub_section_name: "Exposures to corporates, institutions, central governments and central banks, regional governments, local authorities and public sector entities"
article: "162"
article_title: "Maturity"
description: "CRR Article 162: Maturity"
tags: ["crr", "article", "part-three", "title-ii", "chapter-3", "section-4", "sub-section-1"]
amended_by: ["C2", "M9", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "243-246"
timestamp: 2026-11-06
---

# Article 162 - Maturity

1. For exposures for which an institution has not received permission from the competent authority to use own estimates of LGD, the maturity value (M) shall be applied consistently and, either be set at 2,5 years, except for exposures arising from securities financing transactions, for which M shall be 0,5 years, or, alternatively, be calculated in accordance with paragraph 2.

2. For exposures for which an institution applies own estimates of LGD, the maturity value (M) shall be calculated using periods expressed in years, as set out in this paragraph and subject to paragraphs 3, 4 and 5 of this Article. M shall be no greater than five years, except in the cases specified in Article 384(2) where M as specified therein shall be used. M shall be calculated as follows in each of the following cases:

(a) for an instrument subject to a cash flow schedule, M shall be calculated in accordance with the following formula:

$$
M = \max\left\{ 1, \min\left\{ \frac{\sum_{t} t \cdot CF_{t}}{\sum_{t} CF_{t}}, 5 \right\} \right\}
$$

$$
M = \max\left\{ 1, \min\left\{ \frac{\sum_{t} t \cdot CF_{t}}{\sum_{t} CF_{t}}, 5 \right\} \right\}
$$

where $CF_{t}$ denotes the cash flows (principal, interest payments and fees) contractually payable by the obligor in period t;

(b) for derivatives subject to a master netting agreement, M shall be the weighted average remaining maturity of the exposure, where M shall be at least 1 year, and the notional amount of each exposure shall be used for weighting the maturity;

(c) for exposures arising from fully or nearly-fully collateralised derivative instruments listed in Annex II and fully or nearly-fully collateralised margin lending transactions which are subject to a master netting agreement, M shall be the weighted average remaining maturity of the transactions where M shall be at least 10 days;

(d) for repurchase transactions or securities or commodities lending or borrowing transactions which are subject to a master netting agreement, M shall be the weighted average remaining maturity of the transactions where M shall be at least five days. The notional amount of each transaction shall be used for weighting the maturity;

(da) for secured lending transactions which are subject to a master netting agreement, M shall be the weighted average remaining maturity of the transactions where M shall be at least 20 days; the notional amount of each transaction shall be used for weighting the maturity;

(db) for a master netting agreement including more than one of the transaction types corresponding to point (c), (d) or (da) of this paragraph, M shall be the weighted average remaining maturity of the transactions where M shall be at least the longest holding period, expressed in years, applicable to such transactions as provided for in Article 224(2), either 10 days or 20 days, depending on the cases; the notional amount of each transaction shall be used for weighting the maturity;

(e) an institution that has received the permission of the competent authority pursuant to Article 143 to use own PD estimates for purchased corporate receivables, for drawn amounts M shall equal the purchased receivables exposure weighted average maturity, where M shall be at least 90 days. This same value of M shall also be used for undrawn amounts under a committed purchase facility provided that the facility contains effective covenants, early amortisation triggers, or other features that protect the purchasing institution against a significant deterioration in the quality of the future receivables it is required to purchase over the facility's term. Absent such effective protections, M for undrawn amounts shall be calculated as the sum of the longest-dated potential receivable under the purchase agreement and the remaining maturity of the purchase facility, where M shall be at least 90 days;

(f) for any instrument other than those referred to in this paragraph or when an institution is not in a position to calculate M as set out in point (a), M shall be the maximum remaining time, in years, that the obligor is permitted to take to fully discharge its contractual obligations, including the principal, interest, and fees, where M shall be at least one year;

(g) for institutions using the Internal Model Method set out in Section 6 of Chapter 6 to calculate the exposure values, M shall be calculated for exposures to which they apply this method and for which the maturity of the longest-dated contract contained in the netting set is greater than one year in accordance with the following formula:

$$
M = \min\left\{ \frac{\sum_{k} \text{Effective } EE_{t_{k}} \cdot \Delta t_{k} \cdot df_{t_{k}} \cdot s_{t_{k}} + \sum_{k} EE_{t_{k}} \cdot \Delta t_{k} \cdot df_{t_{k}} \cdot (1 - s_{t_{k}})}{\sum_{k} \text{Effective } EE_{t_{k}} \cdot \Delta t_{k} \cdot df_{t_{k}} \cdot s_{t_{k}}}, 5 \right\}
$$

where:

$S_{t k}$ = a dummy variable whose value at future period $t_{k}$ is equal to 0 if $t_{k} > 1$ year and to 1 if $t_{k} \leq 1$;

$EE_{t k}$ = the expected exposure at the future period $t_{k}$;

$\text{Effective} EE_{t k}$ = the effective expected exposure at the future period $t_{k}$;

$\text{df}_{t k}$ = the risk-free discount factor for future time period $t_{k}$;

$\Delta t_{k} = t_{k} - t_{k-1}$;

(h) an institution that uses an internal model to calculate a one-sided credit valuation adjustment (CVA) may use, subject to the permission of the competent authorities, the effective credit duration estimated by the internal model as M.

Subject to paragraph 2, for netting sets in which all contracts have an original maturity of less than one year the formula in point (a) shall apply;

(i) for institutions using the approaches referred to in Article 382a(1), point (a) or (b), to calculate the own funds requirements for the CVA risk of transactions with a given counterparty, M shall be no greater than 1 in the formula set out in Article 153(1), point (iii), for the purpose of calculating the risk-weighted exposure amounts for counterparty risk for the same transactions, as referred to in Article 92(4), point (a) or (g), as applicable;

(j) for revolving exposures, M shall be determined using the maximum contractual termination date of the facility; institutions shall not use the repayment date of the current drawing if that date is not the maximum contractual termination date of the facility.

3. Where the documentation requires daily re-margining and daily revaluation and includes provisions that allow for the prompt liquidation or set off of collateral in the event of default or failure to remargin, M shall be the weighted average remaining maturity of the transactions and M shall be at least one day for:

(a) fully or nearly-fully collateralised derivative instruments listed in Annex II;

(b) fully or nearly-fully collateralised margin lending transactions;

(c) repurchase transactions, securities or commodities lending or borrowing transactions.

In addition, for qualifying short-term exposures which are not part of the institution's ongoing financing of the obligor, M shall be at least one-day. Qualifying short term exposures shall include the following:

(a) exposures to institutions or investment firms arising from the settlement of foreign exchange obligations;

(b) self-liquidating short-term trade finance transactions and corporate purchased receivables, provided that the respective exposures have a residual maturity of up to one year;

(c) exposures arising from settlement of securities purchases and sales within the usual delivery period or two business days;

(d) exposures arising from cash settlements by wire transfer and settlements of electronic payment transactions and prepaid cost, including overdrafts arising from failed transactions that do not exceed a short, fixed agreed number of business days;

(e) issued as well as confirmed letters of credit that are short term, that is, they have a maturity below one year, and are self-liquidating.

4. For exposures to corporates established in the Union which are not large corporates, institutions may choose to set for all such exposures M as set out in paragraph 1 instead of applying paragraph 2.

5. Maturity mismatches shall be treated as specified in Chapter 4.

6. For the purpose of expressing in years the minimum numbers of days referred to in paragraph 2, points (c) to (db), and paragraph 3, the minimum numbers of days shall be divided by 365,25.
