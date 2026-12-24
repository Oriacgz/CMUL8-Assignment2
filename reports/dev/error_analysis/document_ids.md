# DEV baseline error index

An ID appears once per occurrence. Joint incorrect rows count proposals.
See [reference errors](reference_errors.csv) and [joint proposal errors](joint_false_positives.csv).

## Distinct Reference Errors

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | B1_present_on_reference_page | 27 | fflb0108, fqwm0045, frkk0024, fxxp0137, ggbh0038, gxgm0045, hlff0097, ktdb0046, llbh0038, mfvh0129, mqnk0010, npvf0145, ntdn0001, ntwm0045, phfm0045, pjbl0010, ptkv0039, qggm0045, rfmj0110, rtnb0108, rxbh0038, slmb0108, tnvf0145, tydw0051, xnnj0030, xpnd0216, zfvx0047 |
| amount_due | B2_absent_from_ocr | 9 | fjvp0060, frvp0060, grxj0110, lnmx0042, qhpy0036, rhyb0108, smnp0031, tjwn0019, trlw0028 |
| amount_due | misread_text | 9 | gjfj0071, grdb0022, hpfh0022, lzph0118, njkv0007, pjvc0030, pplj0110, qlnb0036, symf0145 |
| amount_due | wrong_box_or_page | 8 | fmly0054, fspb0030, gmlv0002, gqgl0036, gywm0045, hkcx0047, hmxd0060, qzwy0047 |
| invoice_date | B1_present_on_reference_page | 24 | fhhh0144, fkwb0046, fmnp0115, gmlv0002, gtmk0035, hzpx0071, jhnk0189, jnkn0094, kghh0144, mjgy0047, mtvb0105, mydg0033, nqhd0060, ntdn0001, qgng0129, qhpy0036, qxgm0044, qzmg0129, rpxv0061, sfyx0118, tfyx0118, xtmh0034, ylfh0144, yxwd0056 |
| invoice_date | B2_absent_from_ocr | 28 | fflw0037, fhfy0085, fpym0047, gmfh0118, gnfk0009, grlf0045, grxj0110, hkcx0047, hlff0097, hmfk0009, jhlk0189, lhvm0029, lhvx0047, lkxd0060, lpkh0169, lzph0118, myjj0062, nfwb0046, njvl0044, pkjv0131, ppnx0147, qzwy0047, rpbd0105, slmb0108, szkp0031, tjxp0031, tngn0205, xlhd0051 |
| invoice_date | misread_text | 28 | frvp0060, fzdw0051, gxgm0045, hgcf0145, hmfk0009, hpfh0022, hzgk0189, ktdb0046, lnmx0042, mfvh0129, mlfm0033, mqnk0010, mydf0071, mzkd0148, mzpy0060, nhnd0145, nlyx0146, npnk0035, nznk0010, pjvc0030, pmvc0030, qpjd0006, rkfg0101, rxbw0181, rzwf0071, sshp0088, trlw0028, zfnp0115 |
| invoice_date | wrong_box_or_page | 25 | fflb0108, ffyb0108, fjvp0060, fqcm0034, fqwm0045, fsyl0189, fxnb0017, fxxp0137, gjfj0071, gnjh0042, grdb0022, gxbd0006, hgkk0189, hngg0037, hqnv0040, jhpj0035, jjxv0061, kfkh0042, kllh0042, kthk0189, kykj0062, lswj0034, ptkv0039, tjwn0019, zlfd0006 |
| invoice_date | wrong_candidate | 8 | hfhv0061, hpnj0035, jnbn0018, lhxp0073, mkhn0043, npdw0051, pgwj0091, tydw0051 |
| invoice_number | B1_present_on_reference_page | 15 | fkwb0046, hlff0097, hzpn0004, hzpx0071, jhlk0189, jhnk0189, jjxv0061, kllh0042, mzkd0148, nfwb0046, nlyx0146, qzmg0129, rkfg0101, xpnd0216, xtmh0034 |
| invoice_number | B2_absent_from_ocr | 19 | ffyb0108, frvp0060, ftkk0067, fxnb0017, gmfh0118, grlf0045, lnmx0042, lpkh0169, lzph0118, mtvb0105, mzpy0060, njkv0007, nzwj0042, pjbl0010, pkjv0131, ppnx0147, qrmj0107, yxwd0056, zlfd0006 |
| invoice_number | misread_text | 37 | fhfy0085, fqcm0034, fspb0030, gnfk0009, grxj0110, gxgm0045, hjfp0094, hngg0037, jnbn0018, kfkh0042, klcm0044, ktdb0046, kthk0189, lhvm0029, lhxp0073, lswj0034, mhvm0091, mmvy0082, mydf0071, njvl0044, nqhd0060, nsgn0151, ntdn0001, nzjh0042, pgwj0091, phfm0045, pjvc0030, pmvc0030, qhpy0036, qljn0026, qqgm0078, rtnb0108, rzwf0071, sypy0060, tngn0205, trlw0028, xfcv0206 |
| invoice_number | wrong_box_or_page | 34 | fflb0108, fflw0037, fhhh0144, fmly0054, frkk0024, fsgb0114, fxxp0137, fybn0018, fzdw0051, fzkj0025, ghwm0010, gjfj0071, gmlv0002, gnjh0042, gtmk0035, hgcf0145, hgkk0189, hkcx0047, hmxd0060, hpfh0022, hqnv0040, hzgk0189, jhpj0035, jykj0071, kghh0144, kykj0062, lfdl0024, lhvx0047, lkxd0060, lrfb0105, npdw0051, qgng0129, qzwy0047, ysvb0105 |
| invoice_number | wrong_candidate | 8 | fpym0047, fsyl0189, gxbd0006, mjgy0047, rpxv0061, xkfp0094, xlwv0042, ymlb0132 |
| purchase_order_number | B1_present_on_reference_page | 9 | fqcm0034, fspb0030, jfyb0108, mzkd0148, pmvc0030, qljn0026, rhld0148, xlwv0042, xxbc0146 |
| purchase_order_number | B2_absent_from_ocr | 18 | ffyb0108, fmnp0115, fzdw0051, gfnk0010, gmfh0118, grxj0110, hfhv0061, klcm0044, lpkh0169, mqnk0010, nfyb0108, nznk0010, pjbl0010, pplj0110, rfmj0110, slmb0108, tydw0051, xlhd0051 |
| purchase_order_number | misread_text | 7 | fflb0108, hgcf0145, mmvy0082, npdw0051, qgng0129, qzmg0129, xmjb0108 |
| purchase_order_number | wrong_box_or_page | 3 | fjvp0060, fkwb0046, zfnp0115 |
| purchase_order_number | wrong_candidate | 1 | mfvh0129 |
| total_amount | B1_present_on_reference_page | 34 | fhfy0085, fqcm0034, ghwm0010, gmfh0118, gnfk0009, gxbd0006, hzgk0189, jnbn0018, kghh0144, lknk0038, mfvh0129, mkhn0043, msnp0115, mtvb0105, mydf0071, mydg0033, myjj0062, nsgn0151, nsjj0087, nznk0010, nzwj0042, pjvc0030, pmvc0030, ppnx0147, qgng0129, qnvf0025, rpxv0061, tjxp0031, tngn0205, xkfp0094, xmjb0108, xpnd0216, ymlb0132, zfnp0115 |
| total_amount | B2_absent_from_ocr | 13 | fkwb0046, gfnk0010, grlf0045, hfhv0061, jhpj0035, kfkh0042, kllh0042, nfwb0046, nhnd0145, pkjv0131, rzwf0071, szkp0031, xlhd0051 |
| total_amount | misread_text | 9 | gjfj0071, hqnv0040, kthk0189, mzpy0060, nzjh0042, qqgm0078, rhld0148, trlw0028, xxbc0146 |
| total_amount | wrong_box_or_page | 29 | ffpm0094, fhhh0144, fsgb0114, fsyl0189, fxnb0017, gnjh0042, gtmk0035, hgcf0145, hgkk0189, hjfp0094, hkcx0047, hmfk0009, hpnj0035, htkp0045, jjxv0061, jykj0071, kgpj0035, kykj0062, lhvx0047, lkxd0060, lswj0034, mjgy0047, nkxd0060, ptkv0039, rpbd0105, rqkh0042, skxd0060, tjcv0027, ylfh0144 |
| total_amount | wrong_candidate | 13 | fpym0047, fzdw0051, hzpx0071, jhlk0189, jhnk0189, klcm0044, lhvm0029, nlyx0146, npdw0051, qrmj0107, tydw0051, xtmh0034, ysvb0105 |

## Category B Word Form

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | absent | 9 | fjvp0060, frvp0060, grxj0110, lnmx0042, qhpy0036, rhyb0108, smnp0031, tjwn0019, trlw0028 |
| amount_due | single | 27 | fflb0108, fqwm0045, frkk0024, fxxp0137, ggbh0038, gxgm0045, hlff0097, ktdb0046, llbh0038, mfvh0129, mqnk0010, npvf0145, ntdn0001, ntwm0045, phfm0045, pjbl0010, ptkv0039, qggm0045, rfmj0110, rtnb0108, rxbh0038, slmb0108, tnvf0145, tydw0051, xnnj0030, xpnd0216, zfvx0047 |
| invoice_date | absent | 28 | fflw0037, fhfy0085, fpym0047, gmfh0118, gnfk0009, grlf0045, grxj0110, hkcx0047, hlff0097, hmfk0009, jhlk0189, lhvm0029, lhvx0047, lkxd0060, lpkh0169, lzph0118, myjj0062, nfwb0046, njvl0044, pkjv0131, ppnx0147, qzwy0047, rpbd0105, slmb0108, szkp0031, tjxp0031, tngn0205, xlhd0051 |
| invoice_date | merged | 12 | fhhh0144, fmnp0115, gmlv0002, jnkn0094, kghh0144, mydg0033, qgng0129, qzmg0129, sfyx0118, tfyx0118, xtmh0034, ylfh0144 |
| invoice_date | single | 12 | fkwb0046, gtmk0035, hzpx0071, jhnk0189, mjgy0047, mtvb0105, nqhd0060, ntdn0001, qhpy0036, qxgm0044, rpxv0061, yxwd0056 |
| invoice_number | absent | 19 | ffyb0108, frvp0060, ftkk0067, fxnb0017, gmfh0118, grlf0045, lnmx0042, lpkh0169, lzph0118, mtvb0105, mzpy0060, njkv0007, nzwj0042, pjbl0010, pkjv0131, ppnx0147, qrmj0107, yxwd0056, zlfd0006 |
| invoice_number | merged | 4 | hzpn0004, jhlk0189, jhnk0189, xpnd0216 |
| invoice_number | single | 11 | fkwb0046, hlff0097, hzpx0071, jjxv0061, kllh0042, mzkd0148, nfwb0046, nlyx0146, qzmg0129, rkfg0101, xtmh0034 |
| purchase_order_number | absent | 18 | ffyb0108, fmnp0115, fzdw0051, gfnk0010, gmfh0118, grxj0110, hfhv0061, klcm0044, lpkh0169, mqnk0010, nfyb0108, nznk0010, pjbl0010, pplj0110, rfmj0110, slmb0108, tydw0051, xlhd0051 |
| purchase_order_number | merged | 1 | pmvc0030 |
| purchase_order_number | single | 8 | fqcm0034, fspb0030, jfyb0108, mzkd0148, qljn0026, rhld0148, xlwv0042, xxbc0146 |
| total_amount | absent | 13 | fkwb0046, gfnk0010, grlf0045, hfhv0061, jhpj0035, kfkh0042, kllh0042, nfwb0046, nhnd0145, pkjv0131, rzwf0071, szkp0031, xlhd0051 |
| total_amount | merged | 2 | mtvb0105, nsgn0151 |
| total_amount | single | 32 | fhfy0085, fqcm0034, ghwm0010, gmfh0118, gnfk0009, gxbd0006, hzgk0189, jnbn0018, kghh0144, lknk0038, mfvh0129, mkhn0043, msnp0115, mydf0071, mydg0033, myjj0062, nsjj0087, nznk0010, nzwj0042, pjvc0030, pmvc0030, ppnx0147, qgng0129, qnvf0025, rpxv0061, tjxp0031, tngn0205, xkfp0094, xmjb0108, xpnd0216, ymlb0132, zfnp0115 |

## Value Missed

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | B1_present_on_reference_page | 27 | fflb0108, fqwm0045, frkk0024, fxxp0137, ggbh0038, gxgm0045, hlff0097, ktdb0046, llbh0038, mfvh0129, mqnk0010, npvf0145, ntdn0001, ntwm0045, phfm0045, pjbl0010, ptkv0039, qggm0045, rfmj0110, rtnb0108, rxbh0038, slmb0108, tnvf0145, tydw0051, xnnj0030, xpnd0216, zfvx0047 |
| amount_due | B2_absent_from_ocr | 9 | fjvp0060, frvp0060, grxj0110, lnmx0042, qhpy0036, rhyb0108, smnp0031, tjwn0019, trlw0028 |
| amount_due | misread_text | 9 | gjfj0071, grdb0022, hpfh0022, lzph0118, njkv0007, pjvc0030, pplj0110, qlnb0036, symf0145 |
| invoice_date | B1_present_on_reference_page | 24 | fhhh0144, fkwb0046, fmnp0115, gmlv0002, gtmk0035, hzpx0071, jhnk0189, jnkn0094, kghh0144, mjgy0047, mtvb0105, mydg0033, nqhd0060, ntdn0001, qgng0129, qhpy0036, qxgm0044, qzmg0129, rpxv0061, sfyx0118, tfyx0118, xtmh0034, ylfh0144, yxwd0056 |
| invoice_date | B2_absent_from_ocr | 28 | fflw0037, fhfy0085, fpym0047, gmfh0118, gnfk0009, grlf0045, grxj0110, hkcx0047, hlff0097, hmfk0009, jhlk0189, lhvm0029, lhvx0047, lkxd0060, lpkh0169, lzph0118, myjj0062, nfwb0046, njvl0044, pkjv0131, ppnx0147, qzwy0047, rpbd0105, slmb0108, szkp0031, tjxp0031, tngn0205, xlhd0051 |
| invoice_date | misread_text | 28 | frvp0060, fzdw0051, gxgm0045, hgcf0145, hmfk0009, hpfh0022, hzgk0189, ktdb0046, lnmx0042, mfvh0129, mlfm0033, mqnk0010, mydf0071, mzkd0148, mzpy0060, nhnd0145, nlyx0146, npnk0035, nznk0010, pjvc0030, pmvc0030, qpjd0006, rkfg0101, rxbw0181, rzwf0071, sshp0088, trlw0028, zfnp0115 |
| invoice_date | wrong_candidate | 8 | hfhv0061, hpnj0035, jnbn0018, lhxp0073, mkhn0043, npdw0051, pgwj0091, tydw0051 |
| invoice_number | B1_present_on_reference_page | 15 | fkwb0046, hlff0097, hzpn0004, hzpx0071, jhlk0189, jhnk0189, jjxv0061, kllh0042, mzkd0148, nfwb0046, nlyx0146, qzmg0129, rkfg0101, xpnd0216, xtmh0034 |
| invoice_number | B2_absent_from_ocr | 19 | ffyb0108, frvp0060, ftkk0067, fxnb0017, gmfh0118, grlf0045, lnmx0042, lpkh0169, lzph0118, mtvb0105, mzpy0060, njkv0007, nzwj0042, pjbl0010, pkjv0131, ppnx0147, qrmj0107, yxwd0056, zlfd0006 |
| invoice_number | misread_text | 37 | fhfy0085, fqcm0034, fspb0030, gnfk0009, grxj0110, gxgm0045, hjfp0094, hngg0037, jnbn0018, kfkh0042, klcm0044, ktdb0046, kthk0189, lhvm0029, lhxp0073, lswj0034, mhvm0091, mmvy0082, mydf0071, njvl0044, nqhd0060, nsgn0151, ntdn0001, nzjh0042, pgwj0091, phfm0045, pjvc0030, pmvc0030, qhpy0036, qljn0026, qqgm0078, rtnb0108, rzwf0071, sypy0060, tngn0205, trlw0028, xfcv0206 |
| invoice_number | wrong_candidate | 8 | fpym0047, fsyl0189, gxbd0006, mjgy0047, rpxv0061, xkfp0094, xlwv0042, ymlb0132 |
| purchase_order_number | B1_present_on_reference_page | 9 | fqcm0034, fspb0030, jfyb0108, mzkd0148, pmvc0030, qljn0026, rhld0148, xlwv0042, xxbc0146 |
| purchase_order_number | B2_absent_from_ocr | 18 | ffyb0108, fmnp0115, fzdw0051, gfnk0010, gmfh0118, grxj0110, hfhv0061, klcm0044, lpkh0169, mqnk0010, nfyb0108, nznk0010, pjbl0010, pplj0110, rfmj0110, slmb0108, tydw0051, xlhd0051 |
| purchase_order_number | misread_text | 7 | fflb0108, hgcf0145, mmvy0082, npdw0051, qgng0129, qzmg0129, xmjb0108 |
| purchase_order_number | wrong_candidate | 1 | mfvh0129 |
| total_amount | B1_present_on_reference_page | 34 | fhfy0085, fqcm0034, ghwm0010, gmfh0118, gnfk0009, gxbd0006, hzgk0189, jnbn0018, kghh0144, lknk0038, mfvh0129, mkhn0043, msnp0115, mtvb0105, mydf0071, mydg0033, myjj0062, nsgn0151, nsjj0087, nznk0010, nzwj0042, pjvc0030, pmvc0030, ppnx0147, qgng0129, qnvf0025, rpxv0061, tjxp0031, tngn0205, xkfp0094, xmjb0108, xpnd0216, ymlb0132, zfnp0115 |
| total_amount | B2_absent_from_ocr | 13 | fkwb0046, gfnk0010, grlf0045, hfhv0061, jhpj0035, kfkh0042, kllh0042, nfwb0046, nhnd0145, pkjv0131, rzwf0071, szkp0031, xlhd0051 |
| total_amount | misread_text | 9 | gjfj0071, hqnv0040, kthk0189, mzpy0060, nzjh0042, qqgm0078, rhld0148, trlw0028, xxbc0146 |
| total_amount | wrong_candidate | 13 | fpym0047, fzdw0051, hzpx0071, jhlk0189, jhnk0189, klcm0044, lhvm0029, nlyx0146, npdw0051, qrmj0107, tydw0051, xtmh0034, ysvb0105 |

## Value Incorrect

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | B1_present_on_reference_page | 1 | fxxp0137 |
| amount_due | B2_absent_from_ocr | 1 | qhpy0036 |
| amount_due | misread_text | 2 | lzph0118, qlnb0036 |
| invoice_date | B1_present_on_reference_page | 8 | fhhh0144, hzpx0071, jhnk0189, kghh0144, nqhd0060, sfyx0118, tfyx0118, ylfh0144 |
| invoice_date | B2_absent_from_ocr | 6 | lhvm0029, lzph0118, nfwb0046, njvl0044, qzwy0047, szkp0031 |
| invoice_date | misread_text | 11 | fzdw0051, hgcf0145, hpfh0022, hzgk0189, mlfm0033, mydf0071, mzpy0060, nlyx0146, rxbw0181, sshp0088, trlw0028 |
| invoice_date | wrong_candidate | 8 | hfhv0061, hpnj0035, jnbn0018, lhxp0073, mkhn0043, npdw0051, pgwj0091, tydw0051 |
| invoice_number | B1_present_on_reference_page | 7 | fkwb0046, hlff0097, hzpn0004, hzpx0071, jhlk0189, jhnk0189, xpnd0216 |
| invoice_number | B2_absent_from_ocr | 11 | ffyb0108, frvp0060, gmfh0118, grlf0045, lpkh0169, mzpy0060, njkv0007, nzwj0042, pjbl0010, pkjv0131, qrmj0107 |
| invoice_number | misread_text | 32 | fhfy0085, fqcm0034, fspb0030, gnfk0009, gxgm0045, hjfp0094, hngg0037, jnbn0018, kfkh0042, ktdb0046, kthk0189, lhvm0029, lhxp0073, lswj0034, mhvm0091, mmvy0082, njvl0044, nqhd0060, nsgn0151, ntdn0001, nzjh0042, pgwj0091, phfm0045, pjvc0030, pmvc0030, qhpy0036, qljn0026, qqgm0078, rtnb0108, sypy0060, tngn0205, xfcv0206 |
| invoice_number | wrong_candidate | 8 | fpym0047, fsyl0189, gxbd0006, mjgy0047, rpxv0061, xkfp0094, xlwv0042, ymlb0132 |
| purchase_order_number | B1_present_on_reference_page | 4 | fspb0030, jfyb0108, mzkd0148, pmvc0030 |
| purchase_order_number | B2_absent_from_ocr | 14 | ffyb0108, fmnp0115, fzdw0051, gfnk0010, hfhv0061, lpkh0169, mqnk0010, nfyb0108, nznk0010, pjbl0010, pplj0110, rfmj0110, slmb0108, tydw0051 |
| purchase_order_number | misread_text | 6 | fflb0108, mmvy0082, npdw0051, qgng0129, qzmg0129, xmjb0108 |
| purchase_order_number | wrong_candidate | 1 | mfvh0129 |
| total_amount | B1_present_on_reference_page | 7 | fhfy0085, ghwm0010, gxbd0006, hzgk0189, jnbn0018, mtvb0105, xkfp0094 |
| total_amount | B2_absent_from_ocr | 4 | fkwb0046, kfkh0042, nfwb0046, rzwf0071 |
| total_amount | misread_text | 2 | kthk0189, nzjh0042 |
| total_amount | wrong_candidate | 13 | fpym0047, fzdw0051, hzpx0071, jhlk0189, jhnk0189, klcm0044, lhvm0029, nlyx0146, npdw0051, qrmj0107, tydw0051, xtmh0034, ysvb0105 |

## Joint Missed

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | B1_present_on_reference_page | 27 | fflb0108, fqwm0045, frkk0024, fxxp0137, ggbh0038, gxgm0045, hlff0097, ktdb0046, llbh0038, mfvh0129, mqnk0010, npvf0145, ntdn0001, ntwm0045, phfm0045, pjbl0010, ptkv0039, qggm0045, rfmj0110, rtnb0108, rxbh0038, slmb0108, tnvf0145, tydw0051, xnnj0030, xpnd0216, zfvx0047 |
| amount_due | B2_absent_from_ocr | 9 | fjvp0060, frvp0060, grxj0110, lnmx0042, qhpy0036, rhyb0108, smnp0031, tjwn0019, trlw0028 |
| amount_due | misread_text | 9 | gjfj0071, grdb0022, hpfh0022, lzph0118, njkv0007, pjvc0030, pplj0110, qlnb0036, symf0145 |
| amount_due | wrong_box_or_page | 8 | fmly0054, fspb0030, gmlv0002, gqgl0036, gywm0045, hkcx0047, hmxd0060, qzwy0047 |
| invoice_date | B1_present_on_reference_page | 24 | fhhh0144, fkwb0046, fmnp0115, gmlv0002, gtmk0035, hzpx0071, jhnk0189, jnkn0094, kghh0144, mjgy0047, mtvb0105, mydg0033, nqhd0060, ntdn0001, qgng0129, qhpy0036, qxgm0044, qzmg0129, rpxv0061, sfyx0118, tfyx0118, xtmh0034, ylfh0144, yxwd0056 |
| invoice_date | B2_absent_from_ocr | 28 | fflw0037, fhfy0085, fpym0047, gmfh0118, gnfk0009, grlf0045, grxj0110, hkcx0047, hlff0097, hmfk0009, jhlk0189, lhvm0029, lhvx0047, lkxd0060, lpkh0169, lzph0118, myjj0062, nfwb0046, njvl0044, pkjv0131, ppnx0147, qzwy0047, rpbd0105, slmb0108, szkp0031, tjxp0031, tngn0205, xlhd0051 |
| invoice_date | misread_text | 28 | frvp0060, fzdw0051, gxgm0045, hgcf0145, hmfk0009, hpfh0022, hzgk0189, ktdb0046, lnmx0042, mfvh0129, mlfm0033, mqnk0010, mydf0071, mzkd0148, mzpy0060, nhnd0145, nlyx0146, npnk0035, nznk0010, pjvc0030, pmvc0030, qpjd0006, rkfg0101, rxbw0181, rzwf0071, sshp0088, trlw0028, zfnp0115 |
| invoice_date | wrong_box_or_page | 28 | fflb0108, ffyb0108, fjvp0060, fqcm0034, fqwm0045, fsyl0189, fxnb0017, fxxp0137, gjfj0071, gnjh0042, grdb0022, gxbd0006, hgkk0189, hngg0037, hpnj0035, hqnv0040, jhpj0035, jjxv0061, jnbn0018, kfkh0042, kllh0042, kthk0189, kykj0062, lhxp0073, lswj0034, ptkv0039, tjwn0019, zlfd0006 |
| invoice_number | B1_present_on_reference_page | 15 | fkwb0046, hlff0097, hzpn0004, hzpx0071, jhlk0189, jhnk0189, jjxv0061, kllh0042, mzkd0148, nfwb0046, nlyx0146, qzmg0129, rkfg0101, xpnd0216, xtmh0034 |
| invoice_number | B2_absent_from_ocr | 19 | ffyb0108, frvp0060, ftkk0067, fxnb0017, gmfh0118, grlf0045, lnmx0042, lpkh0169, lzph0118, mtvb0105, mzpy0060, njkv0007, nzwj0042, pjbl0010, pkjv0131, ppnx0147, qrmj0107, yxwd0056, zlfd0006 |
| invoice_number | misread_text | 37 | fhfy0085, fqcm0034, fspb0030, gnfk0009, grxj0110, gxgm0045, hjfp0094, hngg0037, jnbn0018, kfkh0042, klcm0044, ktdb0046, kthk0189, lhvm0029, lhxp0073, lswj0034, mhvm0091, mmvy0082, mydf0071, njvl0044, nqhd0060, nsgn0151, ntdn0001, nzjh0042, pgwj0091, phfm0045, pjvc0030, pmvc0030, qhpy0036, qljn0026, qqgm0078, rtnb0108, rzwf0071, sypy0060, tngn0205, trlw0028, xfcv0206 |
| invoice_number | wrong_box_or_page | 38 | fflb0108, fflw0037, fhhh0144, fmly0054, frkk0024, fsgb0114, fsyl0189, fxxp0137, fybn0018, fzdw0051, fzkj0025, ghwm0010, gjfj0071, gmlv0002, gnjh0042, gtmk0035, gxbd0006, hgcf0145, hgkk0189, hkcx0047, hmxd0060, hpfh0022, hqnv0040, hzgk0189, jhpj0035, jykj0071, kghh0144, kykj0062, lfdl0024, lhvx0047, lkxd0060, lrfb0105, mjgy0047, npdw0051, qgng0129, qzwy0047, xkfp0094, ysvb0105 |
| purchase_order_number | B1_present_on_reference_page | 9 | fqcm0034, fspb0030, jfyb0108, mzkd0148, pmvc0030, qljn0026, rhld0148, xlwv0042, xxbc0146 |
| purchase_order_number | B2_absent_from_ocr | 18 | ffyb0108, fmnp0115, fzdw0051, gfnk0010, gmfh0118, grxj0110, hfhv0061, klcm0044, lpkh0169, mqnk0010, nfyb0108, nznk0010, pjbl0010, pplj0110, rfmj0110, slmb0108, tydw0051, xlhd0051 |
| purchase_order_number | misread_text | 7 | fflb0108, hgcf0145, mmvy0082, npdw0051, qgng0129, qzmg0129, xmjb0108 |
| purchase_order_number | wrong_box_or_page | 4 | fjvp0060, fkwb0046, mfvh0129, zfnp0115 |
| total_amount | B1_present_on_reference_page | 34 | fhfy0085, fqcm0034, ghwm0010, gmfh0118, gnfk0009, gxbd0006, hzgk0189, jnbn0018, kghh0144, lknk0038, mfvh0129, mkhn0043, msnp0115, mtvb0105, mydf0071, mydg0033, myjj0062, nsgn0151, nsjj0087, nznk0010, nzwj0042, pjvc0030, pmvc0030, ppnx0147, qgng0129, qnvf0025, rpxv0061, tjxp0031, tngn0205, xkfp0094, xmjb0108, xpnd0216, ymlb0132, zfnp0115 |
| total_amount | B2_absent_from_ocr | 13 | fkwb0046, gfnk0010, grlf0045, hfhv0061, jhpj0035, kfkh0042, kllh0042, nfwb0046, nhnd0145, pkjv0131, rzwf0071, szkp0031, xlhd0051 |
| total_amount | misread_text | 9 | gjfj0071, hqnv0040, kthk0189, mzpy0060, nzjh0042, qqgm0078, rhld0148, trlw0028, xxbc0146 |
| total_amount | wrong_box_or_page | 38 | ffpm0094, fhhh0144, fpym0047, fsgb0114, fsyl0189, fxnb0017, fzdw0051, gnjh0042, gtmk0035, hgcf0145, hgkk0189, hjfp0094, hkcx0047, hmfk0009, hpnj0035, htkp0045, jhlk0189, jhnk0189, jjxv0061, jykj0071, kgpj0035, klcm0044, kykj0062, lhvm0029, lhvx0047, lkxd0060, lswj0034, mjgy0047, nkxd0060, ptkv0039, qrmj0107, rpbd0105, rqkh0042, skxd0060, tjcv0027, tydw0051, ylfh0144, ysvb0105 |

## Joint Location

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | box | 8 | fmly0054, fspb0030, gmlv0002, gqgl0036, gywm0045, hkcx0047, hmxd0060, qzwy0047 |
| invoice_date | box | 26 | fflb0108, ffyb0108, fjvp0060, fqcm0034, fqwm0045, fsyl0189, fxnb0017, fxxp0137, gjfj0071, gnjh0042, grdb0022, gxbd0006, hgkk0189, hngg0037, hpnj0035, hqnv0040, jhpj0035, jjxv0061, kfkh0042, kllh0042, kthk0189, kykj0062, lswj0034, ptkv0039, tjwn0019, zlfd0006 |
| invoice_date | page | 2 | jnbn0018, lhxp0073 |
| invoice_number | box | 34 | fflb0108, fhhh0144, fmly0054, frkk0024, fsgb0114, fxxp0137, fybn0018, fzdw0051, fzkj0025, ghwm0010, gjfj0071, gmlv0002, gnjh0042, gtmk0035, hgcf0145, hgkk0189, hkcx0047, hmxd0060, hpfh0022, hqnv0040, hzgk0189, jhpj0035, jykj0071, kghh0144, kykj0062, lfdl0024, lhvx0047, lkxd0060, lrfb0105, mjgy0047, npdw0051, qgng0129, qzwy0047, ysvb0105 |
| invoice_number | page | 4 | fflw0037, fsyl0189, gxbd0006, xkfp0094 |
| purchase_order_number | box | 3 | fjvp0060, fkwb0046, zfnp0115 |
| purchase_order_number | page | 1 | mfvh0129 |
| total_amount | box | 35 | ffpm0094, fhhh0144, fpym0047, fsgb0114, fxnb0017, fzdw0051, gnjh0042, gtmk0035, hgcf0145, hgkk0189, hkcx0047, hmfk0009, hpnj0035, htkp0045, jhlk0189, jhnk0189, jjxv0061, jykj0071, kgpj0035, klcm0044, kykj0062, lhvm0029, lhvx0047, lkxd0060, lswj0034, mjgy0047, nkxd0060, ptkv0039, qrmj0107, rpbd0105, skxd0060, tjcv0027, tydw0051, ylfh0144, ysvb0105 |
| total_amount | page | 3 | fsyl0189, hjfp0094, rqkh0042 |

## Joint Incorrect

| Field | Category | Count | Document IDs |
|---|---|---:|---|
| amount_due | different_value | 9 | fspb0030, fspb0030, fspb0030, fxxp0137, lzph0118, mmvy0082, qhpy0036, qlnb0036, zfvn0094 |
| amount_due | low_iou | 11 | fmly0054, fspb0030, gmlv0002, gqgl0036, gqgl0036, gywm0045, hkcx0047, hmxd0060, qzwy0047, qzwy0047, zpgl0036 |
| invoice_date | different_value | 82 | fflb0108, fflb0108, fhhh0144, fsgb0114, fspb0030, fspb0030, fxxp0137, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fzdw0051, fzdw0051, gxbd0006, gxbd0006, gxbd0006, hfhv0061, hgcf0145, hjfp0094, hjfp0094, hpfh0022, hpnj0035, hzgk0189, hzpx0071, jhnk0189, jnbn0018, jnbn0018, kggw0051, kghh0144, klcm0044, kthk0189, kthk0189, kthk0189, lhvm0029, lhxp0073, lrfb0105, lrfb0105, lswj0034, lzph0118, mhvm0091, mjbf0145, mjpy0094, mkhn0043, mkhn0043, mlfm0033, mydf0071, mzpy0060, nfwb0046, njvl0044, njvl0044, njvl0044, nlyx0146, npdw0051, nqhd0060, nsgn0151, ntdm0045, nzjh0042, nzjh0042, pgwj0091, phfm0045, qgkw0037, qzwy0047, rxbw0181, sfyx0118, sshp0088, sshp0088, szkp0031, tfyx0118, trlw0028, tydw0051, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xlwv0042, ylfh0144, zfvn0094 |
| invoice_date | low_iou | 31 | fflb0108, ffyb0108, fjvp0060, fqcm0034, fqwm0045, fsyl0189, fxnb0017, fxxp0137, gjfj0071, gjfj0071, gnjh0042, grdb0022, gxbd0006, hgkk0189, hngg0037, hpnj0035, hqnv0040, jhpj0035, jjxv0061, kfkh0042, kllh0042, kthk0189, kykj0062, lswj0034, mkhn0043, ptkv0039, qqgm0078, tjwn0019, zfvn0094, zlfd0006, zpgl0036 |
| invoice_date | wrong_page | 27 | fflb0108, fspb0030, fsyl0189, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, gqgl0036, gxbd0006, gxbd0006, hjfp0094, jnbn0018, jnbn0018, lhxp0073, mjpy0094, pgwj0091, pnnp0115, qqgm0078, rqkh0042, xkfp0094, xkfp0094, xkfp0094, ymlb0132, zpgl0036 |
| invoice_number | different_value | 239 | fflb0108, fflb0108, fflb0108, fflb0108, fflb0108, fflb0108, ffyb0108, fhfy0085, fhfy0085, fhfy0085, fhfy0085, fhfy0085, fjvp0060, fkwb0046, fpym0047, fpym0047, fpym0047, fpym0047, fqcm0034, fqcm0034, frkk0024, frvp0060, frvp0060, frvp0060, frvp0060, fspb0030, fspb0030, fspb0030, fspb0030, fsyl0189, ghwm0010, gmfh0118, gmlv0002, gnfk0009, gnfk0009, gnjh0042, gqgl0036, gqgl0036, grlf0045, grlf0045, grlf0045, gtmk0035, gxbd0006, gxgm0045, gywm0045, hfhv0061, hfhv0061, hfhv0061, hgcf0145, hjfp0094, hjfp0094, hlff0097, hngg0037, hngg0037, htkp0045, hzgk0189, hzpn0004, hzpx0071, hzpx0071, jhlk0189, jhlk0189, jhnk0189, jhnk0189, jhpj0035, jnbn0018, jnbn0018, jnbn0018, jnkn0094, kfkh0042, kfkh0042, kfkh0042, kfkh0042, kfkh0042, kfkh0042, kggw0051, kgpj0035, kgpj0035, ktdb0046, ktdb0046, kthk0189, kthk0189, lfdl0024, lhvm0029, lhxp0073, lhxp0073, lhxp0073, lhxp0073, lhxp0073, lhxp0073, lhxp0073, lhxp0073, lknk0038, lknk0038, lkxd0060, lpkh0169, lrfb0105, lrfb0105, lrfb0105, lswj0034, lswj0034, mhvm0091, mjgy0047, mjgy0047, mjgy0047, mkhn0043, mkhn0043, mkhn0043, mlfm0033, mmvy0082, mmvy0082, mzpy0060, njkv0007, njkv0007, njvl0044, njvl0044, nkxd0060, nlbw0181, npdw0051, npnk0035, npnk0035, npnk0035, nqhd0060, nqhd0060, nsgn0151, nsgn0151, nsgn0151, nsgn0151, nsgn0151, ntdn0001, ntdn0001, nzjh0042, nzjh0042, nzjh0042, nzwj0042, nzwj0042, nzwj0042, nzwj0042, nzwj0042, nzwj0042, nzwj0042, nzwj0042, pgwj0091, phfm0045, pjbl0010, pjvc0030, pkhg0049, pkjv0131, pmvc0030, pmvc0030, pnnp0115, pnnp0115, pnnp0115, pnnp0115, pnnp0115, ptkv0039, ptkv0039, pyhj0042, pyhj0042, pyhj0042, pyhj0042, qgkw0037, qgkw0037, qgkw0037, qgkw0037, qgkw0037, qgkw0037, qgkw0037, qgng0129, qgng0129, qgng0129, qgng0129, qgng0129, qgng0129, qgng0129, qhpy0036, qljn0026, qljn0026, qqgm0078, qqgm0078, qqgm0078, qqgm0078, qrmj0107, qrmj0107, qxcw0148, qxcw0148, qxcw0148, qzwy0047, rhld0148, rhld0148, rhld0148, rpbd0105, rpxv0061, rqkh0042, rqkh0042, rtnb0108, rtnb0108, rxbh0038, rxbw0181, rxbw0181, skxd0060, skxd0060, snjp0107, symf0145, sypy0060, sypy0060, szkp0031, tjcv0027, tjcv0027, tnfm0044, tnfm0044, tnfm0044, tngn0205, tngn0205, tnvf0145, xfcv0206, xfcv0206, xkfp0094, xkfp0094, xlhd0051, xlwv0042, xlwv0042, xlwv0042, xmjb0108, xmjb0108, xmjb0108, xmjb0108, xmjb0108, xmjb0108, xpnd0216, xpnd0216, xpnd0216, xpnd0216, ymlb0132, ymlb0132, ymlb0132, ysvb0105, zfvx0047, zpgl0036, zpgl0036 |
| invoice_number | low_iou | 39 | fflb0108, fhhh0144, fmly0054, frkk0024, fsgb0114, fxxp0137, fybn0018, fzdw0051, fzkj0025, ghwm0010, gjfj0071, gmlv0002, gnjh0042, gqgl0036, grdb0022, gtmk0035, hgcf0145, hgkk0189, hkcx0047, hmxd0060, hpfh0022, hqnv0040, hzgk0189, jhpj0035, jykj0071, kghh0144, kykj0062, lfdl0024, lhvx0047, lkxd0060, lrfb0105, mjgy0047, mkhn0043, npdw0051, qgng0129, qzwy0047, ysvb0105, zfvn0094, zpgl0036 |
| invoice_number | wrong_page | 27 | fflw0037, fflw0037, fsyl0189, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, fybn0018, gqgl0036, gtmk0035, gxbd0006, gxbd0006, hkcx0047, lrfb0105, mfvh0129, mfvh0129, pnnp0115, qgng0129, rqkh0042, xkfp0094, xkfp0094, xmjb0108, ymlb0132, zpgl0036 |
| purchase_order_number | different_value | 72 | fflb0108, fflb0108, fflb0108, fflb0108, ffyb0108, ffyb0108, ffyb0108, ffyb0108, ffyb0108, ffyb0108, ffyb0108, ffyb0108, fkwb0046, fkwb0046, fkwb0046, fmnp0115, fspb0030, fzdw0051, fzdw0051, gfnk0010, hfhv0061, hfhv0061, jfyb0108, kggw0051, lpkh0169, lpkh0169, lpkh0169, lpkh0169, lpkh0169, mfvh0129, mfvh0129, mfvh0129, mfvh0129, mmvy0082, mmvy0082, mmvy0082, mqnk0010, mzkd0148, mzkd0148, nfyb0108, njvl0044, npdw0051, nznk0010, pjbl0010, pjbl0010, pmvc0030, pmvc0030, pplj0110, pplj0110, pplj0110, qgng0129, qgng0129, qgng0129, qzmg0129, qzmg0129, qzmg0129, rfmj0110, rfmj0110, rfmj0110, rhyb0108, rhyb0108, rhyb0108, rtnb0108, rtnb0108, slmb0108, slmb0108, tydw0051, xmjb0108, xmjb0108, zfnp0115, zfnp0115, zfnp0115 |
| purchase_order_number | low_iou | 4 | fjvp0060, fkwb0046, nqhd0060, zfnp0115 |
| purchase_order_number | wrong_page | 2 | mfvh0129, mfvh0129 |
| total_amount | different_value | 67 | fhfy0085, fkwb0046, fkwb0046, fkwb0046, fpym0047, fzdw0051, ghwm0010, gtmk0035, gxbd0006, gxbd0006, gxbd0006, gxbd0006, gxbd0006, gxbd0006, gxbd0006, gxbd0006, hzgk0189, hzpx0071, hzpx0071, jhlk0189, jhnk0189, jnbn0018, jnbn0018, jnbn0018, jnbn0018, jnbn0018, kfkh0042, klcm0044, kthk0189, kthk0189, kthk0189, kthk0189, kthk0189, lhvm0029, mjgy0047, mjgy0047, mjgy0047, mjgy0047, mjgy0047, mtvb0105, nfwb0046, njvl0044, nlyx0146, npdw0051, nzjh0042, pyhj0042, qrmj0107, rzwf0071, tydw0051, xfcv0206, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xkfp0094, xtmh0034, ysvb0105 |
| total_amount | low_iou | 39 | ffpm0094, fhhh0144, fpym0047, fsgb0114, fxnb0017, fzdw0051, gnjh0042, gtmk0035, hgcf0145, hgcf0145, hgkk0189, hgkk0189, hkcx0047, hmfk0009, hpnj0035, htkp0045, jhlk0189, jhnk0189, jjxv0061, jykj0071, kgpj0035, klcm0044, kykj0062, lhvm0029, lhvx0047, lkxd0060, lswj0034, mjgy0047, mjgy0047, nkxd0060, nkxd0060, ptkv0039, qrmj0107, rpbd0105, skxd0060, tjcv0027, tydw0051, ylfh0144, ysvb0105 |
| total_amount | wrong_page | 9 | fsyl0189, fsyl0189, gtmk0035, hjfp0094, mjgy0047, mjgy0047, mjgy0047, pnnp0115, rqkh0042 |
