# Pre-split visual review

An AI assistant visually inspected contact sheets of all 171 pages in 83 flagged PDFs and enlarged selected headers. Only raw scans and screening metadata were used. No reference annotations or extraction results were consulted.

Keep scans together when they reproduce the same transaction, including a copy embedded in another PDF. Repeated terms, letterheads, identical charges or similar layouts alone do not establish that match. Copies within one PDF already stay together.

All 176 flagged pairs represent distinct invoices or packets. The other 267 PDFs passed automatic screening and were not visually reviewed. Missed matches remain possible. The 350 singleton groups in final_groups.json preserve every ID. They impose no vendor separation and assign no development or test roles.

Group numbers follow the non-singleton entries of proposed_groups.json in order. See reviewed_pairs.csv for individual decisions and pairs.json for page-level matches.

| Group | PDF IDs | Why the documents remain separate |
|---|---|---|
| 1 | fflb0108, fmjb0108, hjbl0010, hnjb0108, pjbl0010, xmjb0108 | Microbiological Associates uses original and remittance copies within each packet. All six first-page invoice numbers differ, including consecutive February bills. |
| 2 | fflw0037, qgkw0037 | Digital Equipment bills cover different periods in May and September. Invoice numbers, line items and totals differ. |
| 3 | fklk0189, fqxk0189, hgkk0189, hzgk0189, jhlk0189, jhnk0189, kthk0189, lsnk0189, pyfm0189 | The standard terms page and export forms repeat. All nine front pages have distinct invoice references and dates. |
| 4 | fqwm0045, ggbh0038, glfm0045, gywm0045, jlbh0038, ljbf0145, llbh0038, mjbf0145, mqfm0045, ntdm0045, ntwm0045, qggm0045, qpgm0045, rxbh0038, trvf0145, yrvf0145, zxbh0038 | All 17 Fannon-Ligers forms have different invoice numbers. Law-order runs differ in print quantities, charges and approval marks. |
| 5 | frkk0024, lfdl0024 | EMC bills the same monthly fee for August and October. Separate invoice numbers and approvals. |
| 6 | fspb0030, pjvc0030 | Newsletter Services packet contains four 1983 bills. The standalone bill is dated 1982 and has a different reference and mailing. |
| 7 | fzdw0051, gxgm0045, gxlh0027, jygm0045, kggw0051, klcm0044, lhvm0029, lzfw0051, nmhm0045, npdw0051, phfm0045, pjld0148, srfw0051, symf0145, tydw0051 | Peake Printers repeats its ruled columns. The 15 jobs differ in print descriptions, quantities and amounts due. |
| 8 | ghfk0010, htwk0010 | Martin Media bills have equal dates and totals but different Pittsburgh billboard locations, contracts and invoice numbers. |
| 9 | gnfk0009, hmfk0009 | Warehouse forms show different consignees, carriers, handling fees and dates. |
| 10 | gqgl0036, zpgl0036 | Realcom statements share an account and 13-page format. October and December have distinct bill numbers, balances and call listings. |
| 11 | gspv0105, lhxp0073, lrfb0105, mtvb0105, rnfb0105, rpbd0105, ysvb0105, zfvb0105 | Metropolitan Sunday Newspapers repeats copies within packets. All eight invoice references differ. The two December 1991 bills use consecutive numbers and different placements. |
| 12 | hjfp0094, xkfp0094 | Bozell cover sheets share an approver. Approval dates, amounts and itemized supporting pages differ. |
| 13 | kfkh0042, nzjh0042 | Airborne Express page two resembles the standalone second page. Invoice numbers, shipment rows and circled totals differ. |
| 14 | msnp0115, zfnp0115 | Hazleton bills cover different projects, study descriptions, dates and amounts. |
| 15 | nkxd0060, skxd0060 | Blue Rock bills the same job at different stages. Third installment and final billing have separate numbers, dates and amounts. |
| 16 | nlbw0181, rxbw0181 | Management Science Associates bills cover July and October work with different report descriptions and totals. |
| 17 | pmgh0144, tphh0144 | Rowland packets have different authorizations and disjoint invoice numbers across all ten pages. Even the May 19 bills cover distinct expenses. |
| 18 | sfyx0118, tfyx0118 | Ehrhart-Babic charges the same price for consecutive biweekly sales checks 26 and 27. Job numbers and field dates differ. |
| 19 | tngn0205, xfcv0206 | Thomas Cook forms show different travelers, itineraries, travel months and ticket costs. |
