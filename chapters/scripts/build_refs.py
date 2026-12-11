"""Merge the reference lists of Chapters 1-3 into one APA list (text only)."""
import re, os
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def block(f, a, b):
    L = open(os.path.join(CH, f), encoding="utf-8").read().split("\n")
    i = next(n for n, l in enumerate(L) if l.startswith(a)); j = next(n for n, l in enumerate(L) if n > i and l.startswith(b))
    return [l.strip() for l in L[i+1:j] if l.strip()]
def entries(lines):
    return [l for l in lines if re.match(r"^[\*A-Za-z].*\(\d{4}[a-z]?|^[\*A-Za-z].*\(n\.d\.", l) and "[As listed in Chapter 1" not in l
            and not l.startswith("(") and not l.startswith("Notes") and not l.startswith("- ")]
src = []
src += [("03", e) for e in entries(block("03_review_fixes_chapter1.md", "### Reference list (alphabetical", "Course documents"))]
src += [("07", e) for e in entries(block("07_chapter2_rrl.md", "## 7. Reference list", "## 8."))]
src += [("05", e) for e in entries(block("05_lag_licence_nfa_chapter1.md", "### Reference list additions", "### Change log"))]
# Stage F (F9): entries not cited anywhere in the paper are dropped (APA: the list holds cited works only).
# They stay in the working files' own lists (Supplementary Files S3, S5, S7). Letters are then re-assigned.
UNCITED = ("Department of Agriculture. (2025e,", "Department of Agriculture. (2026c,", "Manila Bulletin. (2025b,",
           "Manila Bulletin. (2026,", "Philippine Statistics Authority, Provincial Statistical Office Agusan del Norte. (2025)",
           "SunStar Cebu. (2026,", "Tribune. (", "Philippine Rice Research Institute. (2025)",
           "University of the Philippines Law Center. (n.d.-b). *Department Circular No. 07")
def fix(e):
    e = e.replace("Department of Agriculture. (2025f).", "Department of Agriculture. (2025e).")
    e = e.replace("Manila Bulletin. (2025a,", "Manila Bulletin. (2025,")
    e = e.replace("Inquirer. (2022, September 18)", "Philippine Daily Inquirer. (2022, September 18)")
    e = e.replace("(arXiv:2407.00698). arXiv. https://arxiv.org/abs/2407.00698v1", "(arXiv:2407.00698v1). arXiv. https://arxiv.org/abs/2407.00698v1")
    e = re.sub(r"\s*\*\((replaces|updates) the earlier entry\)\*", "", e)
    # Stage J (11 Dec 2026): researcher inputs, clean DC 04/07 copies, NAR entries and pages re-opened that day
    for a, b in STAGE_J + STAGE_K:
        e = e.replace(a, b)
    return e
STAGE_J = [
    (" [Number confirmed by DC No. 07, s. 2025; signing month illegible in the scan: VERIFY]",
     " [Signed February 18, 2025; document code DA-CO-OSEC-DC20250218-00003]"),
    (" [Signed April 8, 2025; supplied PDF]. [URL — fill in from the DA issuances page]",
     " [Signed April 8, 2025; filed April 10, 2025, National Administrative Register Reg. No. 25-0418]. https://naro.law.upd.edu.ph/issuances/4485"),
    ("Retrieved [access date — fill in], from [URL — fill in from the page]",
     "Retrieved December 9, 2026 (metadata re-checked December 11, 2026), from https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2M__2018NEW/0042M4ARN01.px/table/tableViewLayout2/?rxid=b280288f-f255-476c-9204-9f8b83fbd051"),
    ("https://openstat.psa.gov.ph/About [access date — group to fill]", "Retrieved December 11, 2026, from https://openstat.psa.gov.ph/About"),
    ("https://openstat.psa.gov.ph/Terms. Retrieved December 10, 2026 [group to confirm with its own dated screenshot]",
     "Retrieved December 10, 2026, from https://openstat.psa.gov.ph/Terms"),
    ("https://psa.gov.ph/statistics/price-situationer/selected-agri-commodities [Stored copy showing the June 2024 first-phase release; access date — fill in]",
     "Retrieved December 11, 2026, from https://psa.gov.ph/statistics/price-situationer/selected-agri-commodities [an earlier stored copy shows the June 2024 first-phase release]"),
    ("https://psa.gov.ph/updates-palay-rice-and-corn-prices [access date — fill in]",
     "Retrieved December 11, 2026, from https://psa.gov.ph/updates-palay-rice-and-corn-prices"),
    ("*Bulletin of the IEEE Computer Society Technical Committee on Data Engineering*, 3–13 [volume and issue: VERIFY].",
     "*Bulletin of the IEEE Computer Society Technical Committee on Data Engineering, 23*(4), 3–13 [volume and issue as given in the article's own reference list, \"this issue\"]."),
    ("*1.16. Probability calibration* (version 1.9.1).", "*1.16. Probability calibration* (version 1.10.0)."),
]
# Stage K (11 Dec 2026): records opened on the web that day (the attachments named by the group did not arrive)
STAGE_K = [
    ("Santos. (2024).", "Santos, M. G., Tiongco, M., Inocencio, A., & Cororaton, C. (2024)."),
    ("https://www.dlsu.edu.ph/wp-content/uploads/2024/03/BER_Jan2024_12Santos.pdf [Only the surname is printed on the title page; given name and any co-authors: VERIFY]",
     "https://doi.org/10.59588/2243-786X.1044"),
    ("Eustacio, H. B. S., Ty, R. S. D., & Ocampo, S. R. (n.d.). *An application of dynamic Bayesian networks in the context of Philippine rice food security* [Conference paper]. De La Salle University.",
     "Eustacio, H. B. S., Ty, R. S. D., & Ocampo, S. R. (2020, June 17–19). *An application of dynamic Bayesian networks in the context of Philippine rice food security* [Paper presentation]. DLSU Research Congress 2020, De La Salle University."),
    (" [Authors confirmed on the title page; year and venue not printed on the paper; the URL indicates the 2020 DLSU Research Congress: VERIFY]",
     " [First author's surname as printed on the paper; the congress programme and DLSU's thesis record spell it \"Estacio\"]"),
    ("*Flexible imputation of missing data* (2nd ed.). (n.d.). Sections 1.2 and 2.7. https://stefvanbuuren.name/fimd/ [Second edition shown on the home page; author not shown on the pages opened: VERIFY]",
     "van Buuren, S. (2018). *Flexible imputation of missing data* (2nd ed.). Chapman & Hall/CRC. https://stefvanbuuren.name/fimd/"),
    ("National Institute of Standards and Technology. (n.d.). *1.3.5.17. Detection of outliers*. https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm [Handbook title not printed on the page: VERIFY]",
     "National Institute of Standards and Technology. (n.d.). 1.3.5.17. Detection of outliers. In *NIST/SEMATECH e-handbook of statistical methods*. https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm"),
    # K2 (after the group re-sent the chapter PDF): edition identified; entry replaced in full
    ("International Monetary Fund. (n.d.). *Temporarily and permanently missing prices and quality change* (Chapter 6) [Consumer price index manual chapter]. https://imf.org/~/media/Files/Data/CPI/chapter-6-missing-prices-and-quality-adjustment.ashx [Manual edition and co-publishers not shown in the text: VERIFY]",
     "International Monetary Fund. (2020). Temporarily and permanently missing prices and quality change. In *Consumer price index manual: Concepts and methods, 2020* (Chapter 6, pp. 121–160). https://www.elibrary.imf.org/display/book/9781484354841/ch06.xml"),
]
NEW_K3 = [
    "Yao, R. T., Shively, G. E., & Masters, W. A. (2005). *How successful are government interventions in food markets? Insights from the Philippine rice market* (Staff Paper No. 05-06). Department of Agricultural Economics, Purdue University. https://ageconsearch.umn.edu/record/28669/files/sp050006.pdf",
    "Philippine Daily Inquirer. (2023, September 2). *Malacañang says price cap on rice effective Tuesday, Sept. 5*. https://newsinfo.inquirer.net/?p=1825579",
    "Philstar.com. (2026, July 9). *Rice price cap extension pushed amid lower food prices*. https://www.philstar.com/business/2026/07/09/2540771/rice-price-cap-extension-pushed-amid-lower-food-prices",
]
EO102 = ("Office of the President. (2025c). *Executive Order No. 102, s. 2025: Extending the suspension of importation of regular milled "
         "and well-milled rice until 31 December 2025*. https://lawphil.net/executive/execord/eo2025/eo_102_2025.html")
def key(e):
    m = re.match(r"^(.*?)\((\d{4}[a-z]?|n\.d\.(?:-[a-z])?)", e)
    return (re.sub(r"\W", "", m.group(1)).lower(), m.group(2)) if m else (e[:40], "")
merged = {}
for s, e in src:
    merged[key(fix(e))] = fix(e)          # later sources (07 after 03; 05 last) override
merged = {k: v for k, v in merged.items() if not v.startswith(UNCITED)}
merged[key(EO102)] = EO102
merged = {k: v for k, v in merged.items() if not v.startswith("Yao, R. T., Shively, G. E., & Masters, W. A. (2007)")}  # K3: cited as the 2005 staff paper
for e in NEW_K3: merged[key(e)] = e
refs = sorted(merged.values(), key=lambda e: re.sub(r"[\*\W]", "", e).lower())
refs.append("Paja, P. J. (2026) is also the course's Context Sample Paper (project file).") if False else None
open(os.path.join(CH, "paper_parts/references.md"), "w", encoding="utf-8").write("# REFERENCES\n\n" + "\n\n".join(refs) + "\n")
print(len(refs), "entries")
for e in refs: print(" -", e[:90])
