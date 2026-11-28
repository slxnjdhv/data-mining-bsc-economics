# Source note: NFHS-5 district data (`nfhs5_districts_long.csv`)

## What the file is
- District fact-sheet indicators from the **National Family Health Survey 2019–21 (NFHS-5)**, with the matching **NFHS-4 (2015–16)** value where one exists.
- Original publisher: International Institute for Population Sciences (IIPS), Mumbai, and the Ministry of Health and Family Welfare (MoHFW), Government of India. Fact-sheet PDFs: http://rchiips.org/nfhs/
- Machine-readable compilation: Pratap Vardhan, "NFHS-5" repository, https://github.com/pratapvardhan/NFHS-5 (file `NFHS-5-Districts.csv`; raw: https://raw.githubusercontent.com/pratapvardhan/NFHS-5/master/NFHS-5-Districts.csv). The book copy is byte-identical in size (4,153,783 bytes) to the repository file as checked on 16 November 2026.
- Licence of the compilation: **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/). You may copy, adapt and redistribute it, including commercially, if you give credit and indicate changes.

## Coverage (state this whenever you report results)
- **Phase 1 release only: 341 districts (340 unique district names; "Aurangabad" appears in both Bihar and Maharashtra) in 21 states and union territories.**
- States/UTs: Andaman and Nicobar Islands, Andhra Pradesh, Assam, Bihar, Dadra & Nagar Haveli and Daman & Diu, Goa, Gujarat, Himachal Pradesh, Jammu and Kashmir, Karnataka, Kerala, Ladakh, Maharashtra, Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, Telangana, Tripura, West Bengal.
- **Not covered** (Phase 2 states, released November 2021): among others Uttar Pradesh, Madhya Pradesh, Rajasthan, Odisha, Jharkhand, Chhattisgarh, Tamil Nadu, Punjab, Haryana, Uttarakhand, Delhi, Arunachal Pradesh. Several high-stunting states are therefore missing, so results do not describe all of India.
- 104 indicators per district, long format: `State, State-Code, District, Indicator, NFHS-5, NFHS-4, NFHS-5-note, NFHS-4-note`.
- Notes: "Percentage not shown; based on fewer than 25 unweighted cases" (treat the value as missing) and "Based on 25-49 unweighted cases" (use with caution). NFHS-4 values are blank for districts created after 2015–16 (stunting has NFHS-4 values for 262 of 341 districts).

## Search for a full-India (707-district) file, 16 November 2026
| Source | What was found | Usable as the book file? |
|---|---|---|
| rchiips.org/nfhs | Official district fact sheets for all 707 districts, as PDFs | Official, but PDF only; no CSV |
| Harvard Dataverse, doi:10.7910/DVN/42WNZF | "NFHS-5: Health Indicators for States of India" (Pratap Vardhan), CC BY 4.0 | No: **state-level** only (28 states, 8 UTs, 131 indicators) |
| data.gov.in catalog "National Family Health Survey-5 (NFHS-5) - India Districts Factsheet Data" | Official catalog under the Government Open Data Licence – India (GODL) | Promising, but the portal is script-driven and the file could not be downloaded or checked automatically. **Author to download by hand and compare** (see below) |
| github.com/SaiSiddhardhaKalla/NFHS | State-wise CSVs said to cover 707 districts (Phase 1 + 2), converted from the PDFs; a change file for 641 districts | No: **no licence** in the repository (GitHub API reports none), and the README lists known extraction errors (e.g. some Chhattisgarh districts) |
| Mendeley Data, doi:10.17632/t3s358sfzg.1 ("NFHS 5 district wise data") | CC BY 4.0, single .xls; description says values are re-calculated | No: coverage and indicator definitions undocumented; not the same fact-sheet indicators |

**Decision:** keep the Phase 1 CC BY 4.0 file as the book dataset. No full-coverage file with an open licence and the same indicators could be verified, so no `nfhs5_districts_all_long.csv` was created.

**Author action (optional upgrade):** download the data.gov.in "India Districts Factsheet Data" resource by hand. If it has the same indicator wording, 707 districts and the GODL licence, convert it to the same long format, save it as `data/nfhs5_districts_all_long.csv`, and rerun `lab_tests/capstone_solution.py` with `DATA_FILE` pointed at it.

## How to cite
In text: (IIPS & ICF, 2021; Vardhan & K, 2020).

- International Institute for Population Sciences (IIPS) and ICF. (2021). *National Family Health Survey (NFHS-5), 2019–21: District Fact Sheets*. Mumbai: IIPS. http://rchiips.org/nfhs/
- Vardhan, P., & K, B. (2020). *Dataset for NFHS-5: National Family Health Survey (2019-20)* [Dataset]. GitHub. https://github.com/pratapvardhan/NFHS-5. Licensed under CC BY 4.0.

Attribution line for figures: "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only."

[VERIFY: exact publisher wording and year on the district fact-sheet PDFs at rchiips.org; release date of the Phase 2 fact sheets.]
