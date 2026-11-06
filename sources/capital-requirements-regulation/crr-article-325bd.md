---
regulation: "Regulation (EU) No 575/2013"
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE IV"
title_name: "OWN FUNDS REQUIREMENTS FOR MARKET RISK"
chapter: "CHAPTER 1b"
chapter_name: "Alternative internal model approach"
section: "Section 2"
section_name: "General requirements"
article: "325bd"
article_title: "Liquidity horizons"
description: "CRR Article 325bd: Liquidity horizons"
tags: ["crr", "article", "part-three", "title-iv", "chapter-1b", "section-2"]
amended_by: ["C7", "M8", "M17"]
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "533-536"
timestamp: 2026-11-06
---

# Article 325bd - Liquidity horizons

1. Institutions shall map each risk factor of positions assigned to the trading desks for which they have been granted permission as referred to in Article 325az(2), or for which they are in the process of being granted such permission, to one of the broad categories of risk factors listed in Table 2 and to one of the broad sub-categories of risk factors listed in that Table.

2. The liquidity horizon of a risk factor of the positions referred to in paragraph 1 shall be the liquidity horizon of the corresponding broad sub-category of risk factors to which it has been mapped.

3. By way of derogation from paragraph 1 of this Article, for a given trading desk, an institution may decide to replace the liquidity horizon of a broad sub-category of risk factors listed in Table 2 of this Article with one of the longer liquidity horizons listed in Table 1 of Article 325bc. Where an institution takes such a decision, the longer liquidity horizon shall apply to all the modellable risk factors of the positions assigned to that trading desk that have been mapped to that broad sub-category of risk factors for the purpose of calculating the partial expected shortfall measures in accordance with point (c) of Article 325bc(1).

An institution shall notify the competent authorities of the trading desks and the broad sub-categories of risk factors to which it decides to apply the treatment referred to in the first subparagraph.

4. For the purpose of calculating the partial expected shortfall measures in accordance with point (c) of Article 325bc(1), the effective liquidity horizon of a given modellable risk factor of a given trading book position or a non-trading book position that is subject to foreign exchange or commodity risk shall be calculated as follows:

$$
EffectiveLH = \begin{cases} SubCatLH & \text{if } Mat > LH_{5} \\ \min\left(SubCatLH,\ \min_{j}\{LH_{j}/LH_{j} \geq Mat\}\right) & \text{if } LH_{1} \leq Mat \leq LH_{5} \\ LH_{1} & \text{if } Mat < LH_{1} \end{cases}
$$

where:

$EffectiveLH$ = the effective liquidity horizon;

$\text{Mat}$ = the maturity of the trading book position;

$SubCatLH$ = the length of liquidity horizon of the modellable risk factor determined in accordance with paragraph 1; and

$\min_{j}\{LH_{j}/LH_{j} \geq Mat\}$ = the length of one of the liquidity horizons listed in Table 1 of Article 325bc which is the nearest liquidity horizon above the maturity of the trading book position.

5. Currency pairs that are composed of the euro and the currency of a Member State participating in ERM II shall be included in the most liquid currency pairs sub-category within the broad category of foreign exchange risk factor of Table 2.

5a. Currencies of Member States participating in ERM II shall be included in the most liquid currencies and domestic currency sub-category within the broad category of interest rate risk factor of Table 2.

6. An institution shall verify the appropriateness of the mapping referred to in paragraph 1 on at least a monthly basis.

7. EBA shall develop draft regulatory technical standards to specify:

(a) how institutions are to map the risk factors of the positions referred to in paragraph 1 to broad categories of risk factors and broad sub-categories of risk factors for the purposes of paragraph 1;

(b) which currencies constitute the most liquid currencies sub-category of the broad category of interest rate risk factor of Table 2;

(c) which currency pairs constitute the most liquid currency pairs sub-category of the broad category of foreign exchange risk factor of Table 2;

(d) the definitions of small market capitalisation and large market capitalisation for the purposes of the equity price and volatility sub-category of the broad category of equity risk factor of Table 2.

EBA shall submit those draft regulatory technical standards to the Commission by 28 March 2020.

Power is delegated to the Commission to supplement this Regulation by adopting the regulatory technical standards referred to in the first subparagraph in accordance with Articles 10 to 14 of Regulation (EU) No 1093/2010.

Table 2

|Col1|Table 2|Col3|Col4|
|---|---|---|---|
|Broad categories of risk<br>factors|Broad sub-categories of risk factors|Liquidity<br>horizons|Length of the liquidity<br>horizon (in days)|
|Interest rate|Most liquid currencies and domestic currency|1|10|
|Interest rate|Other currencies (excluding most liquid currencies)|2|20|
|Interest rate|Volatility|4|60|
|Interest rate|Other types|4|60|
|Credit spread|Central government, including central banks, of<br>Member States|2|20|
|Credit spread|Covered bonds issued by credit institutions in<br>Member States (Investment Grade)|2|20|
|Credit spread|Sovereign (Investment grade)|2|20|
|Credit spread|Sovereign (High yield)|3|40|
|Credit spread|Corporate (Investment grade)|3|40|
|Credit spread|Corporate (High yield)|4|60|
|Credit spread|Volatility|5|120|
|Credit spread|Other types|5|120|
|Equity|Equity price (Large market capitalisation)|1|10|
|Equity|Equity price (Small market capitalisation)|2|20|
|Equity|Volatility (Large market capitalisation)|2|20|
|Equity|Volatility (Small market capitalisation)|4|60|
|Equity|Other types|4|60|

|Broad categories of risk<br>factors|Broad sub-categories of risk factors|Liquidity<br>horizons|Length of the liquidity<br>horizon (in days)|
|---|---|---|---|
|Foreign exchange|Most liquid currency pairs|1|10|
|Foreign exchange|Other<br>currency<br>pairs<br>(excluding<br>most<br>liquid<br>currency pairs)|2|20|
|Foreign exchange|Volatility|3|40|
|Foreign exchange|Other types|3|40|
|Commodity|Energy price and carbon emissions price|2|20|
|Commodity|Precious metal price and non-ferrous metal price|2|20|
|Commodity|Other commodity prices (excluding energy price,<br>carbon emissions price, precious metal price and<br>non-ferrous metal price)|4|60|
|Commodity|Energy volatility and carbon emissions volatility|4|60|
|Commodity|Precious metal volatility and non-ferrous metal<br>volatility|4|60|
|Commodity|Other commodity volatilities (excluding energy<br>volatility, carbon emissions volatility, precious<br>metal volatility and non-ferrous metal volatility)|5|120|
|Commodity|Other types|5|120|
