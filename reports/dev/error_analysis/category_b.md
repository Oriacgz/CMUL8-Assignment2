# Category B audit

Only the original B cases are included. A single normalized token takes precedence over a merged match anywhere on page 1. B2 means no whole normalized span on any page. No cases occurred only on later pages.

| Field | Single | Merged | B1 | B2 | Total |
|---|---:|---:|---:|---:|---:|
| invoice_number | 11 | 4 | 15 | 19 | 34 |
| invoice_date | 12 | 12 | 24 | 28 | 52 |
| total_amount | 32 | 2 | 34 | 13 | 47 |
| amount_due | 27 | 0 | 27 | 9 | 36 |
| purchase_order_number | 8 | 1 | 9 | 18 | 27 |
| Overall | 90 | 19 | 109 | 87 | 196 |

## B1 present on reference page

| ID | Field | Reference | Normalized | Form | OCR words or best local excerpt |
|---|---|---|---|---|---|
| fflb0108 | amount_due | $5,450.00 | 5450.00 | single | 5,450.00 |
| fhfy0085 | total_amount | 75,000.00 | 75000.00 | single | 75,000.00 |
| fhhh0144 | invoice_date | August 10, 1984 | 1984-08-10 | merged | August + 10, + 1984 |
| fkwb0046 | invoice_number | 016756847 | 016756847 | single | 016756847 |
| fkwb0046 | invoice_date | 05-12-88 | 1988-05-12 | single | 05-12-88 |
| fmnp0115 | invoice_date | November 5, 1984 | 1984-11-05 | merged | November + 5, + 1984 |
| fqcm0034 | total_amount | 10.00T | 10.00 | single | 10 |
| fqcm0034 | purchase_order_number | NONE | NONE | single | NONE |
| fqwm0045 | amount_due | 212.98 | 212.98 | single | 212.98 |
| frkk0024 | amount_due | $7,990.00 | 7990.00 | single | 7,990.00 |
| fspb0030 | purchase_order_number | 354/1302-5200 | 354/1302-5200 | single | 354/1302-5200 |
| fxxp0137 | amount_due | 115,870.15 | 115870.15 | single | 115,870.15 |
| ggbh0038 | amount_due | 283.75 | 283.75 | single | 283.75 |
| ghwm0010 | total_amount | $7,308.00 | 7308.00 | single | $7,308.00 |
| gmfh0118 | total_amount | 2,851.75 | 2851.75 | single | 2851.75 |
| gmlv0002 | invoice_date | December 17, 1991 | 1991-12-17 | merged | December + 17, + 1991 |
| gnfk0009 | total_amount | $78.75 | 78.75 | single | $78.75 |
| gtmk0035 | invoice_date | 12/12/97 | 1997-12-12 | single | 12/12/97 |
| gxbd0006 | total_amount | 2,820.00 | 2820.00 | single | 2,820.00 |
| gxgm0045 | amount_due | 12775.00 | 12775.00 | single | 12775 |
| hlff0097 | invoice_number | 005241 | 005241 | single | 005241 |
| hlff0097 | amount_due | $11,500 | 11500.00 | single | $11,500 |
| hzgk0189 | total_amount | 85000.00 | 85000.00 | single | 85000 |
| hzpn0004 | invoice_number | CBH 96-01 | CBH96-01 | merged | CBH + 96-01 |
| hzpx0071 | invoice_number | 40543 | 40543 | single | 40543 |
| hzpx0071 | invoice_date | 4/14/86 | 1986-04-14 | single | 4/14/86 |
| jfyb0108 | purchase_order_number | 351B | 351B | single | 351B |
| jhlk0189 | invoice_number | VC 3847/A-G | VC3847/A-G | merged | VC + 3847/A-G |
| jhnk0189 | invoice_number | ATT/0362 | ATT/0362 | merged | ATT + /0362 |
| jhnk0189 | invoice_date | 21/09/2000 | 2000-09-21 | single | 21/09/2000 |
| jjxv0061 | invoice_number | 43805 | 43805 | single | 43805 |
| jnbn0018 | total_amount | 2,305.35 | 2305.35 | single | 2,305.35 |
| jnkn0094 | invoice_date | July 15, 1999 | 1999-07-15 | merged | July + 15, + 1999 |
| kghh0144 | invoice_date | December 19, 1983 | 1983-12-19 | merged | December + 19, + 1983 |
| kghh0144 | total_amount | 675.00 | 675.00 | single | 675.00 |
| kllh0042 | invoice_number | F1651355 | F1651355 | single | F1651355 |
| ktdb0046 | amount_due | $48.52 | 48.52 | single | $48.52 |
| lknk0038 | total_amount | $9,275.51 | 9275.51 | single | $9,275.51 |
| llbh0038 | amount_due | 4496.68 | 4496.68 | single | 4496.68 |
| mfvh0129 | total_amount | $15,000.00 | 15000.00 | single | $15,000.00 |
| mfvh0129 | amount_due | 88,000.00 | 88000.00 | single | 88,000.00 |
| mjgy0047 | invoice_date | 05/13/88 | 1988-05-13 | single | 05/13/88 |
| mkhn0043 | total_amount | 29,375.00 | 29375.00 | single | 29,375.00 |
| mqnk0010 | amount_due | 27762.00 | 27762.00 | single |  27762..00 |
| msnp0115 | total_amount | $1200.00 | 1200.00 | single | $1200.00 |
| mtvb0105 | invoice_date | 1-10-91 | 1991-01-10 | single | 1-10-91 |
| mtvb0105 | total_amount | 5,788.50CR | 5788.50 | merged | 5, + 788.50CR |
| mydf0071 | total_amount | 42,206.75 | 42206.75 | single | 42,206.75 |
| mydg0033 | invoice_date | October 30, 1986 | 1986-10-30 | merged | October + 30, + 1986 |
| mydg0033 | total_amount | $169.96 | 169.96 | single | $169.96 |
| myjj0062 | total_amount | $1,172,740.80 | 1172740.80 | single | $1,172,740.80 |
| mzkd0148 | invoice_number | #34797 | 34797 | single | #34797 |
| mzkd0148 | purchase_order_number | 84057/1302-5100 | 84057/1302-5100 | single | 84057/1302-5100 |
| nfwb0046 | invoice_number | 133764746 | 133764746 | single | 133764746 |
| nlyx0146 | invoice_number | 196768P | 196768P | single | 196768P |
| npvf0145 | amount_due | 729.20 | 729.20 | single | 729.20 |
| nqhd0060 | invoice_date | 02-26-2001 | 2001-02-26 | single | 02-26-2001 |
| nsgn0151 | total_amount | $28,400.00 | 28400.00 | merged | $28 + ,400.00 |
| nsjj0087 | total_amount | $115,754.00 | 115754.00 | single | $115,754.00 |
| ntdn0001 | invoice_date | 2/4/77 | 1977-02-04 | single | 2/4/77 |
| ntdn0001 | amount_due | $2,607.00 | 2607.00 | single | $2,607.00 |
| ntwm0045 | amount_due | 72.00 | 72.00 | single | 72.00 |
| nznk0010 | total_amount | 400.00 | 400.00 | single | $400.00 |
| nzwj0042 | total_amount | $3.36 | 3.36 | single | $3.36 |
| phfm0045 | amount_due | 740.00 | 740.00 | single | 740.00 |
| pjbl0010 | amount_due | $2,002.24 | 2002.24 | single | 2,002.24 |
| pjvc0030 | total_amount | 254.25 | 254.25 | single | 254.25 |
| pmvc0030 | total_amount | 256.90 | 256.90 | single | 256.90 |
| pmvc0030 | purchase_order_number | 310-1302 5200 | 310-13025200 | merged | 310-1302 + 5200 |
| ppnx0147 | total_amount | 56.18 | 56.18 | single | 56.18 |
| ptkv0039 | amount_due | 1, 458.27 | 1458.27 | single | 1,458.27 |
| qggm0045 | amount_due | 144.00 | 144.00 | single | 144.00 |
| qgng0129 | invoice_date | September 9, 1981 | 1981-09-09 | merged | September + 9, + 1981 |
| qgng0129 | total_amount | $123,000.00 | 123000.00 | single | $123,000.00 |
| qhpy0036 | invoice_date | 5/10/79 | 1979-05-10 | single | 5/10/79 |
| qljn0026 | purchase_order_number | NONE | NONE | single | NONE |
| qnvf0025 | total_amount | 715.00 | 715.00 | single | 715.00 |
| qxgm0044 | invoice_date | 03/12/90 | 1990-03-12 | single | 03/12/90 |
| qzmg0129 | invoice_number | 1543-1 | 1543-1 | single | 1543-1 |
| qzmg0129 | invoice_date | November 14, 1983 | 1983-11-14 | merged | November + 14, + 1983 |
| rfmj0110 | amount_due | $5,400.00 | 5400.00 | single | 5,400.00 |
| rhld0148 | purchase_order_number | 84057/1302-5200 | 84057/1302-5200 | single | 84057/1302-5200 |
| rkfg0101 | invoice_number | 11300701 | 11300701 | single | 11300701 |
| rpxv0061 | invoice_date | 06/29/98 | 1998-06-29 | single | 06/29/98 |
| rpxv0061 | total_amount | 104.10 | 104.10 | single | 104.10 |
| rtnb0108 | amount_due | $1, 300.00 | 1300.00 | single | 1.300.00 |
| rxbh0038 | amount_due | 755.70 | 755.70 | single | 755.70 |
| sfyx0118 | invoice_date | January 24, 1994 | 1994-01-24 | merged | January + 24, + 1994 |
| slmb0108 | amount_due | $42,242.00 | 42242.00 | single | $42,242. |
| tfyx0118 | invoice_date | December 17, 1993 | 1993-12-17 | merged | December + 17, + 1993 |
| tjxp0031 | total_amount | 315.35 | 315.35 | single | 315.35 |
| tngn0205 | total_amount | 162.00 | 162.00 | single | 162. |
| tnvf0145 | amount_due | 1 420.02 | 1420.02 | single | 1420.02 |
| tydw0051 | amount_due | 203.52 | 203.52 | single | 203.52 |
| xkfp0094 | total_amount | 91,943.91 | 91943.91 | single | 91,943.91 |
| xlwv0042 | purchase_order_number | NONE | NONE | single | NONE |
| xmjb0108 | total_amount | $3, 825.50 | 3825.50 | single | 3,825.50 |
| xnnj0030 | amount_due | $15,725.00 | 15725.00 | single | 15,725.00 |
| xpnd0216 | invoice_number | 3568 | 3568 | merged | 3 + 5 + 6 + 8 |
| xpnd0216 | total_amount | $ 2,495.97 | 2495.97 | single | $2,495.97 |
| xpnd0216 | amount_due | 795.97 | 795.97 | single | 795.97 |
| xtmh0034 | invoice_number | 6875 | 6875 | single | 6875 |
| xtmh0034 | invoice_date | February 14, 1991 | 1991-02-14 | merged | February + 14, + 1991 |
| xxbc0146 | purchase_order_number | 17264 | 17264 | single | 17264 |
| ylfh0144 | invoice_date | November 17, 1983 | 1983-11-17 | merged | November + 17, + 1983 |
| ymlb0132 | total_amount | 14,037.30CR | 14037.30 | single | 14,037.30CR |
| yxwd0056 | invoice_date | 4/29/83 | 1983-04-29 | single | 4/29/83 |
| zfnp0115 | total_amount | 21,680.00 | 21680.00 | single | 21,680.00 |
| zfvx0047 | amount_due | 977.26 | 977.26 | single | 977.26 |

## B2 absent from ocr

| ID | Field | Reference | Normalized | Form | OCR words or best local excerpt |
|---|---|---|---|---|---|
| fflw0037 | invoice_date | 05/26/89 | 1989-05-26 | absent | 05/26/89} |
| ffyb0108 | invoice_number | 9052648 | 9052648 | absent | (9052648 |
| ffyb0108 | purchase_order_number | 351B | 351B | absent | “(351B) |
| fhfy0085 | invoice_date | 01/08/99 | 1999-01-08 | absent | 9900002-1N |
| fjvp0060 | amount_due | 1,66667 | 166667 | absent | â€” |
| fkwb0046 | total_amount | 571.94 | 571.94 | absent | â€” |
| fmnp0115 | purchase_order_number | 346-A | 346-A | absent | 346-A~ |
| fpym0047 | invoice_date | 11/03/97 | 1997-11-03 | absent | â€” |
| frvp0060 | invoice_number | 3040004 | 3040004 | absent | 5549904 |
| frvp0060 | amount_due | 8333.35 | 8333.35 | absent | â€” |
| ftkk0067 | invoice_number | TRA-120939 | TRA-120939 | absent | TRA-~120939 |
| fxnb0017 | invoice_number | PM1002 | PM1002 | absent | &#124;PM1002 |
| fzdw0051 | purchase_order_number | 88015/1312-5201 | 88015/1312-5201 | absent | 83a15 /IS\2- |
| gfnk0010 | total_amount | 2,050.00 | 2050.00 | absent | â€” |
| gfnk0010 | purchase_order_number | 354B | 354B | absent | C3548 |
| gmfh0118 | invoice_number | 330528 | 330528 | absent | 330528) |
| gmfh0118 | invoice_date | 04/12/93 | 1993-04-12 | absent | 04/12/93] |
| gmfh0118 | purchase_order_number | 10 | 10 | absent | I0 |
| gnfk0009 | invoice_date | 4/29/98 | 1998-04-29 | absent | fe/29/08 |
| grlf0045 | invoice_number | TBIS-00078 | TBIS-00078 | absent | FRIS-CO6O7S |
| grlf0045 | invoice_date | 10-15-87 | 1987-10-15 | absent | â€” |
| grlf0045 | total_amount | 48.1 | 48.10 | absent | 46. 1. |
| grxj0110 | invoice_date | 2/6/87 | 1987-02-06 | absent | {276787 |
| grxj0110 | amount_due | 450.00 | 450.00 | absent | â€” |
| grxj0110 | purchase_order_number | 006A | 006A | absent | ‘COo6a |
| hfhv0061 | total_amount | 1414.4 | 1414.40 | absent | ‘44144 |
| hfhv0061 | purchase_order_number | 98020228 | 98020228 | absent | Seozp2z8 |
| hkcx0047 | invoice_date | 3 31 80 | 1980-03-31 | absent | 3 31] 80 |
| hlff0097 | invoice_date | 12/22/97 | 1997-12-22 | absent | 12/22/97. |
| hmfk0009 | invoice_date | 2/26/98 | 1998-02-26 | absent | [2/26/98 |
| jhlk0189 | invoice_date | 20/07/2000 | 2000-07-20 | absent | "20/07/2000. |
| jhpj0035 | total_amount | 132.57 | 132.57 | absent | 132-57 |
| kfkh0042 | total_amount | $392.99 | 392.99 | absent | â€” |
| klcm0044 | purchase_order_number | 86024/1303-5200 | 86024/1303-5200 | absent | /1303- |
| kllh0042 | total_amount | $8.88 | 8.88 | absent | â€” |
| lhvm0029 | invoice_date | 01/18/90 | 1990-01-18 | absent | 94718790 |
| lhvx0047 | invoice_date | 7/01/91 | 1991-07-01 | absent | 2ZO\C9N |
| lkxd0060 | invoice_date | 4/10/2000 | 2000-04-10 | absent | 4fior2000 |
| lnmx0042 | invoice_number | 02-0372-J | 02-0372-J | absent | a2—0372—1 |
| lnmx0042 | amount_due | 7,820.18 | 7820.18 | absent | 7, Sei. 18 |
| lpkh0169 | invoice_number | 120672 | 120672 | absent | 6 |
| lpkh0169 | invoice_date | 03/10/00 | 2000-03-10 | absent | 03/ |
| lpkh0169 | purchase_order_number | 23647 | 23647 | absent | â€” |
| lzph0118 | invoice_number | 042471 | 042471 | absent | 9424a7i |
| lzph0118 | invoice_date | 4/23/93 | 1993-04-23 | absent | .agBa79% |
| mqnk0010 | purchase_order_number | 227F | 227F | absent | â€” |
| mtvb0105 | invoice_number | 00763 | 00763 | absent | â€” |
| myjj0062 | invoice_date | 3/8/96 | 1996-03-08 | absent | Ve806 |
| mzpy0060 | invoice_number | 024927 | 024927 | absent | OF492 |
| nfwb0046 | invoice_date | 01/11/88 | 1988-01-11 | absent | 01/11/88" |
| nfwb0046 | total_amount | $177.66 | 177.66 | absent | â€” |
| nfyb0108 | purchase_order_number | 351B | 351B | absent | 35187 |
| nhnd0145 | total_amount | $4,021.16 | 4021.16 | absent | â€” |
| njkv0007 | invoice_number | EIL09510230 | EIL09510230 | absent | ETLOSSLOR@SG |
| njvl0044 | invoice_date | 3/15/88 | 1988-03-15 | absent | (3/15/88 |
| nznk0010 | purchase_order_number | 2868 | 2868 | absent | 2506 |
| nzwj0042 | invoice_number | 6814263-FB92 | 6814263-FB92 | absent | 6814263-FB92&#124; |
| pjbl0010 | invoice_number | 1789010 | 1789010 | absent | 17990480 |
| pjbl0010 | purchase_order_number | 30052 | 30052 | absent | â€” |
| pkjv0131 | invoice_number | 15296 | 15296 | absent | â€” |
| pkjv0131 | invoice_date | October 27. 1977 | 1977-10-27 | absent | 27. |
| pkjv0131 | total_amount | $1,917.00 | 1917.00 | absent | â€” |
| pplj0110 | purchase_order_number | 348C | 348C | absent | C3a8c) |
| ppnx0147 | invoice_number | 2203 | 2203 | absent | â€” |
| ppnx0147 | invoice_date | 02/22/90 | 1990-02-22 | absent | â€” |
| qhpy0036 | amount_due | $1,285.96 | 1285.96 | absent | 285.4 |
| qrmj0107 | invoice_number | 00615 | 00615 | absent | OO415 |
| qzwy0047 | invoice_date | 10/18/88 | 1988-10-18 | absent | â€” |
| rfmj0110 | purchase_order_number | 117A | 117A | absent | â€” |
| rhyb0108 | amount_due | $14,000.00 | 14000.00 | absent | ($14,000.00) |
| rpbd0105 | invoice_date | 12-03-91 | 1991-12-03 | absent | 12-03~+91 |
| rzwf0071 | total_amount | 447.34CR | 447.34 | absent | 447a37€R |
| slmb0108 | invoice_date | 4/20/90 | 1990-04-20 | absent | â€” |
| slmb0108 | purchase_order_number | 348A | 348A | absent | (348A |
| smnp0031 | amount_due | $177.89 | 177.89 | absent | â€” |
| szkp0031 | invoice_date | 10/29/87 | 1987-10-29 | absent | 1 0/29/87 |
| szkp0031 | total_amount | 1213.60 | 1213.60 | absent | â€” |
| tjwn0019 | amount_due | 67,798.32 | 67798.32 | absent | 67,798.32) |
| tjxp0031 | invoice_date | 5/31/87 | 1987-05-31 | absent | 5434/87&#124; |
| tngn0205 | invoice_date | 08-OCT-85 | 1985-10-08 | absent | O8-0CT-35 |
| trlw0028 | amount_due | $ 200.00 | 200.00 | absent | BQO. |
| tydw0051 | purchase_order_number | 1309-5201 | 1309-5201 | absent | â€” |
| xlhd0051 | invoice_date | 6-15-87 | 1987-06-15 | absent | 6-15~87 |
| xlhd0051 | total_amount | $353.85 | 353.85 | absent | ~------$353.85 |
| xlhd0051 | purchase_order_number | 84057/1308 | 84057/1308 | absent | NoPO#84057/1308-5+66- |
| yxwd0056 | invoice_number | 82-166 | 82-166 | absent | 46g |
| zlfd0006 | invoice_number | 348 | 348 | absent | â€” |
