"""Coverage of EU legislation in force by the Lean formalisation.

Lists every basic (not amending) regulation and directive in force, groups it by chapter of the
Directory of European Union legislation in force, and gives each act a status derived from the
repository:

  formalised  the act is modelled in EuLawLean/ and the modules cover its core provisions;
  partial     the act is modelled, but only a few articles or one part of it;
  todo        everything else.

Separately, and not counted as coverage, each act is flagged when it is a source act of a
cross-reference domain of tools/crossref/fetch.py (DOMAINS): its references to other acts have
been checked, but its rules are not formalised.

The modelled acts are the hand-reviewed table MODELLED below (with the rule used to tell
"formalised" from "partial"). As a check, the script also scans the headings of the module
docstrings under EuLawLean/ for act numbers and warns about any act in scope that is named in a
heading but missing from MODELLED.

Data source: the Publications Office CELLAR SPARQL endpoint
(https://publications.europa.eu/webapi/rdf/sparql), CDM properties:
  cdm:resource_legal_id_celex, cdm:resource_legal_in-force, cdm:resource_legal_id_sector,
  cdm:resource_legal_type (R, L), cdm:resource_legal_repertoire (REP: basic act listed in the
  Directory; LIE: linked, i.e. amending, act; CADUC: lapsed), cdm:work_has_resource-type
  (REG, REG_IMPL, REG_DEL, DIR, ...), cdm:work_created_by_agent (EP, CONSIL, COM, ECB),
  cdm:resource_legal_is_about_concept_directory-code (authority table dir-eu-legal-act),
  cdm:resource_legal_date_end-of-validity, cdm:expression_title (English), cdm:work_cites_work
  (incoming citations, counted per citing sector: 3 legislation, 6 case law).

Queries are sequential, split by decade of the CELEX number (the endpoint refuses to sort large
results), with a pause between requests; every response is cached (gzip) under
tools/coverage/data/sparql, so reruns are offline. Use --refresh to ignore the cache.

Article coverage: for modelled acts with a hand list in tools/coverage/articles/*.json and a
cached article list in tools/coverage/data/articles/, articles.py summary() gives the articles
covered out of the articles in force; an act with every article covered is shown as "complete".
extras.py adds the section "Beyond basic acts" (Commission acts, Treaty and Charter articles,
CJEU cases, cross-reference checker) at the end of COVERAGE.md.

Outputs: COVERAGE.md and coverage/<chapter>.md at the repository root, and
tools/coverage/data/acts.tsv (every act in scope, Commission acts included).

Run from the repository root:  python3 -I tools/coverage/coverage.py [--refresh]
Python 3 standard library only. Reads tools/crossref/fetch.py (DOMAINS, parsed, not imported) and
tools/crossref/overrides.json; writes nothing there.
"""

import ast
import gzip
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(HERE, "data")
sys.path.insert(0, HERE)  # python3 -I leaves the script directory out of sys.path
import articles  # noqa: E402
import extras  # noqa: E402
ENDPOINT = "https://publications.europa.eu/webapi/rdf/sparql"
REFRESH = "--refresh" in sys.argv
PAUSE = 1.0
DATE = "10 December 2026"
TODAY = "2026-12-10"

PREFIX = "PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>\n"
STR = "<http://www.w3.org/2001/XMLSchema#string>"
TRUE = '"1"^^<http://www.w3.org/2001/XMLSchema#boolean>'
CB = "http://publications.europa.eu/resource/authority/corporate-body/"
DIR = "http://publications.europa.eu/resource/authority/dir-eu-legal-act/"
DECADES = ["3195", "3196", "3197", "3198", "3199", "3200", "3201", "3202"]

# ---------------------------------------------------------------- modelled acts (hand-reviewed)
#
# Rule. "formalised" (core provisions): the modules cover the mechanism that the act exists for
# (its central rights, obligations, thresholds or procedure), across its main operative
# chapters, so that a typical question under the act can be answered by the model.
# "partial" (a few articles): the modules cover one chapter, one procedure or a handful of
# articles of a larger act, and most of its operative provisions are not modelled.
# Acts only mentioned in a docstring (context, cross-references) are not counted. Amending acts
# whose changes are modelled (2026/2202, 2023/2842, 2024/1468, ...) are not basic acts and are
# covered through the act they amend.
MODELLED = {
    "32021R1058": ("formalised", "Regional/ERDF", "ERDF and Cohesion Fund as amended by 2024/795, 2024/3236 and 2025/1914: all specific objectives and their dates (Art. 3), dedicated priorities, exceptional pre-financing and co-financing derogations (Art. 3(1a) to (1c)), natural disaster rules, thematic concentration by GNI group or category of region with Art. 4(7) to (12) counting rules, scope Arts. 5 and 6 (large enterprises, InvestEU), exclusions and fossil fuel limits Art. 7, mid-term review Art. 7a (pre-financing, 10 % threshold, 2030 extension, border uplift, climate transfer), indicators Art. 8 and Annex II, 8 % urban Art. 11, EUI, I3, outermost regions Art. 14, delegation; CPR Cohesion Fund eligibility list and Art. 110 amounts; Annex I indicators only in part"),
    # celex: (status, modules, scope)
    "32013L0059": ("partial", "Nuclear/BSS", "Basic Safety Standards: scope and exclusions, principles, dose limits (occupational with the five-year and lens options, apprentices and students, pregnant workers, public), reference levels (existing and emergency situations, emergency workers, radon, building materials index, air crew), exposed workers, categories A and B, monitoring, medical surveillance, record retention, outside workers, graded approach and clearance, exemption values for a subset of nuclides with the mixture rule, high-activity sealed source values, medical exposures, emergency arrangements, dates; not modelled: discharge authorisations, expert recognition, orphan sources, existing-exposure strategies, the full exemption tables"),
    "32011L0070": ("formalised", "Nuclear/Waste", "spent fuel and radioactive waste: scope, ultimate responsibility, disposal abroad and export conditions with exceptions, national framework and programme contents, regulator independence, licensing, funding, transparency, reports every 3 years, self-assessment and peer review at least every 10 years, transposition"),
    "32006L0117": ("formalised", "Nuclear/Waste", "shipments of radioactive waste and spent fuel: scope and exclusions, shipment types, applicant and authority, acknowledgement and consent periods with tacit consent, refusal grounds, reshipment, validity, receipt acknowledgement, cost liability, prohibited exports, standard document, reports, transitional rules; exemption values are inputs"),
    "32016R0052": ("formalised", "Nuclear/FoodWater", "maximum permitted levels of radioactive contamination after a nuclear accident: food, minor food and feed levels by group, nuclide grouping, dried products, implementing Regulations and their limits, placing on the market and transit; committee procedure and the minor food list not modelled"),
    "31989R2219": ("formalised", "Nuclear/FoodWater", "export ban on food and feed above the maximum permitted levels, read with Reg 2016/52; definition of feedingstuffs; entry into force"),
    "32013L0051": ("formalised", "Nuclear/FoodWater", "radioactivity in drinking water: scope and exemptions, parametric values (radon, tritium, indicative dose), national radon level and remedial level, screening, derived concentrations and detection limits, sum formula, monitoring frequencies, remedial duties, points of compliance, transposition"),
    "31999L0003": ("formalised", "Nuclear/FoodWater", "Community list of foods treated with ionising radiation (dried herbs, spices and vegetable seasonings up to 10 kGy), free movement, dates"),
    "32009L0071": ("formalised", "Nuclear/Safety", "Nuclear Safety Directive as amended by 2014/87: scope, accidents and incidents, national framework, regulator independence and tasks, non-delegable licence holder responsibility, emergency arrangements, transparency, safety objective, defence in depth, periodic safety reviews, self-assessments and peer reviews, reports, transposition and waiver"),
    "32021R0948": ("formalised", "Nuclear/Safety", "European Instrument for International Nuclear Safety Cooperation 2021-2027: envelope, objectives, programming, implementation thresholds, provisioning and review, eligibility, cooperation criteria, evaluation and dates"),
    "31962L0302": ("formalised", "Nuclear/Safety", "skilled employment in nuclear energy: definition, Annex list of jobs, authorisation without nationality conditions"),
    "32006R0765": ("formalised", "Sanctions/EuropeAsia, Sanctions/Belarus2", "Belarus: asset freeze criteria and derogations, circumvention, export, transit and import bans by list with exemptions, authorisation and refusal rules, information exchange on authorisations, legacy contracts, securities, loans, deposits and crypto, public financing, services, transactions ban, road transport, aviation ban and flight plans, no-claims with non-recognition of third-country and ISDS decisions, recovery of ISDS damages, partner-country exchanges, review and duration; annex lists not modelled"),
    "32023R0888": ("formalised", "Sanctions/EuropeAsia", "Moldova destabilisation: criteria, asset freeze and derogations with notice periods, humanitarian exemption and deemed authorisation, circumvention, liability, no-claims, cooperation, scope, review, duration; annex lists not modelled"),
    "32019R1890": ("formalised", "Sanctions/EuropeAsia", "Türkiye drilling in the Eastern Mediterranean: criteria, asset freeze and derogations, circumvention, liability, no-claims, cooperation, scope, review, duration, listing history (empty since 26 November 2025)"),
    "32025R0487": ("formalised", "Sanctions/EuropeAsia", "implementing 2019/1890: deletion of one entry, modelled as listing counts with the parent regime"),
    "32017R1509": ("formalised", "Sanctions/EuropeAsia", "DPRK: import and export bans by annex with derogations, catch-all, joint ventures, transfer thresholds with linked aggregation, banking prohibitions, mission accounts, asset freezes with UN Committee conditions, humanitarian exemption, ports, aircraft, vessel services, ship-to-ship transfers, no-claims, review; annex lists not modelled"),
    "32013R0401": ("formalised", "Sanctions/EuropeAsia", "Myanmar/Burma: repression equipment, military assistance, dual-use to military end-users, monitoring equipment, derogations, asset freeze criteria and derogations, humanitarian exemption and deemed authorisation, circumvention, no-claims, scope, review, duration; annex lists not modelled"),
    "32012R0267": ("formalised", "Sanctions/IranYemenLibya", "Iran nuclear regime after the 2025 snapback: export, import, investment, asset freeze, transfer, banking, insurance and shipping measures, all exemptions and derogations including the wind-down to 1 January 2026, Committee procedures, final provisions; annex lists not modelled"),
    "32023R1529": ("formalised", "Sanctions/IranYemenLibya", "Iran drones, missiles and freedom of navigation: export and transit ban, ports and locks, criteria, derogations with silence rule, reporting, no-claims, duration; annex lists not modelled"),
    "32014R1352": ("formalised", "Sanctions/IranYemenLibya", "Yemen UN regime: arms-related ban, asset freeze, humanitarian carve-out, Committee-conditioned derogations, crediting, no-claims, UN-only listing; annex lists not modelled"),
    "32016R0044": ("formalised", "Sanctions/IranYemenLibya", "Libya: repression and migrant-smuggling items, arms embargo and exemptions, asset freezes, derogations including Libyan Investment Authority rules, vessels, no-claims, review; annex lists not modelled"),
    "32012R0258": ("formalised", "Security/Firearms", "firearms export authorisation under the UN Firearms Protocol: scope and exclusions, kinds of authorisation, consultation and objection, import and transit checks with tacit non-objection, processing times, validity, simplified procedures, suspension, mandatory refusals, records, transition to the recast 2025/41 (applies from 12 February 2029); Annex I codes not modelled"),
    "32022L2557": ("formalised", "Security/CriticalEntities", "Critical Entities Resilience Directive: sectors and carve-outs, identification by 17 July 2026 and notification, resilience obligations and their timing, risk assessments, national strategies, incident notification within 24 hours and follow-up, entities of particular European significance and advisory missions, reporting and transposition dates; supervision powers and penalty amounts left to Member States"),
    "32025R1106": ("formalised", "Security/SAFE", "Security Action for Europe: product categories, common procurement and its derogation, EUR 150 billion loans, maturity, 15 % pre-financing, 60 % concentration cap, request and decision deadlines, payment requests and suspension, eligibility of entities and the 35 % non-EU component cost limit; implementing decisions as test data"),
    "32014R0833": ("formalised", "Sanctions/Russia833, Sanctions/Russia833B", "export bans by annex with transit bans, exemptions, derogations, legacy contracts, wind-downs and divestment; import bans (oil, LNG, steel quotas, gold, diamonds, Annex XXI quotas); oil price cap and storage; energy and mining investment; aviation, port and road transport bans; tankers and shadow fleet; LNG reloading, terminals and projects; Ukrainian cultural goods; securities and loans; transaction bans with exemptions, wind-downs, account-closing and divestment derogations; deposits, crypto and Central Bank measures; banknotes, ratings, procurement, programmes, trusts; services; critical infrastructure and gas storage; IP offices, donations, reinsurance, diplomats travel; media; no-Russia clause, best efforts, due diligence; no-claims, damages, anti-suit, forum, ISDS; Paks II; customs release; liability, circumvention, scope, duration; annex lists not modelled"),
    "32023R0180": ("formalised", "Sanctions/Russia833", "date from which the Art. 2f broadcasting ban applies to four outlets (1 February 2023); names not modelled"),
    "32023R0722": ("formalised", "Sanctions/Russia833", "date from which the Art. 2f broadcasting ban applies to two outlets (10 April 2023); names not modelled"),
    "32024R1776": ("formalised", "Sanctions/Russia833", "date from which the Art. 2f broadcasting ban applies to four outlets (25 June 2024); names not modelled"),
    "32025R0701": ("formalised", "Sanctions/Russia833", "date from which the Art. 2f broadcasting ban applies to eight outlets (9 April 2025); names not modelled"),
    "32024R1673": ("formalised", "Sanctions/Russia833", "CSD windfall contribution under Art. 5a of Reg 833/2014: report and audited statement deadlines, payment within 5 working days, reconciliation, retained amounts, record keeping"),
    "32017R2063": ("formalised", "Sanctions/Americas", "Venezuela: military services, repression and surveillance equipment and monitoring services with derogations, asset freeze with ownership and control, criteria, derogations and humanitarian exemption with silence rule, information duty, circumvention, liability, no-claims, review, duration, scope; annex lists not modelled"),
    "32019R1716": ("formalised", "Sanctions/Americas", "Nicaragua: asset freeze with ownership and control, criteria, derogations, humanitarian exemption and silence rule, crediting, information duty, circumvention, liability, no-claims, duration, scope; annex list not modelled"),
    "32022R2309": ("formalised", "Sanctions/Americas", "Haiti: arms embargo and derogations, asset freeze for the UN and Council lists, criteria, humanitarian exemption, derogations with Sanctions Committee steps, reporting, no-claims, review, duration, scope; annex lists not modelled"),
    "32024R0287": ("formalised", "Sanctions/Americas", "Guatemala: asset freeze with ownership and control, criteria, derogations, humanitarian exemption and silence rule, crediting, information duty, reporting and circumvention, no-claims, review, duration, scope; annex list not modelled"),
    "32018R1542": ("formalised", "Sanctions/Thematic", "chemical weapons regime: listing criteria, asset freeze, derogations and exemptions including the humanitarian exemption and silence rule, prior decisions and contracts, crediting, no-claims, circumvention, liability, scope, duration; annex names not modelled"),
    "32019R0796": ("formalised", "Sanctions/Thematic", "cyber-attacks regime: field of application and significant-effect factors, asset freeze, derogations, humanitarian exemption, no-claims, circumvention, liability, scope, duration; annex names not modelled"),
    "32020R1998": ("formalised", "Sanctions/Thematic", "global human rights regime: violations and actors covered, asset freeze, derogations, humanitarian exemption with asterisk carve-out, no-claims, circumvention, liability, scope, duration; annex names not modelled"),
    "32024L1226": ("formalised", "Sanctions/Thematic", "sanctions crimes directive: offences, EUR 10 000 threshold and aggregation, serious negligence, humanitarian carve-out, attempt, minimum maximum prison terms, legal-person fines, aggravating and mitigating circumstances, limitation, jurisdiction, dates; confiscation, cooperation and statistics not modelled"),
    "32003R0147": ("formalised", "Sanctions/AfricaA", "Somalia: financing and technical assistance ban, exemptions and authorisations with committee procedures, charcoal ban, IED components, pre-arrival declarations, scope"),
    "32004R0314": ("formalised", "Sanctions/AfricaA", "Zimbabwe arms embargo and repression equipment as amended by 2026/384 (asset freeze deleted): derogations without retroactivity, mining explosives, exemption, scope, duration; item list not modelled"),
    "32005R1183": ("formalised", "Sanctions/AfricaA", "DR Congo: arms embargo on non-governmental actors as rewritten by 2026/2374, UN and Council asset freezes with criteria, humanitarian exemption and authorisation, committee procedures, liens, liability, no-claims, circumvention, scope, end dates; annex names not modelled"),
    "32009R1284": ("formalised", "Sanctions/AfricaA", "Guinea asset freeze: criterion, derogations, humanitarian exemption and deemed authorisation, liens, liability, circumvention, review, duration; annex names not modelled"),
    "32010R0356": ("formalised", "Sanctions/AfricaA", "Somalia UN asset freeze: criteria, humanitarian exemption, committee no-objection and approval, liens, military services ban, liability, scope; annex names not modelled"),
    "32014R0224": ("formalised", "Sanctions/AfricaA", "Central African Republic: arms embargo on armed groups, asset freeze criteria, humanitarian exemption, committee procedures, liens, prior contracts, liability, no-claims, circumvention, scope; annex names not modelled"),
    "32014R0747": ("formalised", "Sanctions/AfricaA", "Sudan (Darfur): arms-related services ban and derogations, UN asset freeze, humanitarian exemption, committee procedures, liens, liability, no-claims, review; annex names not modelled"),
    "32023R2147": ("formalised", "Sanctions/AfricaA", "Sudan political transition: gold import ban, mining goods export ban with cyanide wind-down, asset freeze criteria, derogations, humanitarian exemption and deemed authorisation, reporting by listed persons, circumvention, no-claims, review, duration; annex names not modelled"),
    "32012R0036": ("formalised", "Sanctions/Levant", "Syria after the 2025 lifting: remaining export, service and cultural-property restrictions, asset freeze and criteria, all derogations and exemptions with notice periods and deemed grants, no-claims, liability, reporting, review, scope, duration; annex lists not modelled"),
    "32024R1517": ("formalised", "Sanctions/Levant", "implementing 36/2012: Annex II changes, modelled in the listing timeline with the parent regime"),
    "32025R0408": ("formalised", "Sanctions/Levant", "implementing 36/2012: delistings and the Central Bank of Syria moved to Annex IIb, spent on 29 May 2025, modelled as a timeline with the parent regime"),
    "32006R1412": ("formalised", "Sanctions/Levant", "Lebanon arms-related services: prohibitions, derogations (notification, 14-day objection, UNIFIL routes, prior authorisation), scope"),
    "32021R1275": ("formalised", "Sanctions/Levant", "Lebanon: asset freeze and criteria, derogations and humanitarian exemption, reporting, circumvention, liability, no-claims, review, scope, duration; Annex I empty"),
    "32006R0305": ("formalised", "Sanctions/Levant", "Hariri assassination: asset freeze, humanitarian exemption, derogations subject to Sanctions Committee approval, crediting, reporting, liability, scope; Annex I empty"),
    "32014R0208": ("formalised", "Sanctions/RussiaRegimes", "misappropriated Ukrainian state funds: asset freeze, derogations, cooperation, circumvention, liability, no-claims, review, duration, scope; annex names not modelled"),
    "32014R0692": ("formalised", "Sanctions/RussiaRegimes", "Crimea and Sevastopol: import ban with the Ukrainian certificate, investment ban and grandfathered contracts, goods, services and software bans with exceptions and derogations, tourism and cruise port ban, authorisations, circumvention, no-claims, damages and forum, scope, duration; goods annexes not modelled"),
    "32022R0263": ("formalised", "Sanctions/RussiaRegimes", "non-government controlled areas of Donetsk, Kherson, Luhansk and Zaporizhzhia: territorial prohibitions with exceptions and derogations, humanitarian exemption, absolute tourism ban, grandfathered contracts, no-claims, damages, forum, scope, duration; goods annexes not modelled"),
    "32024R1485": ("formalised", "Sanctions/RussiaRegimes", "situation in Russia: repression-equipment ban and authorisation regime, asset freeze with derogations including divestment, humanitarian derogation and silence rule, reporting, liability, no-claims, review, scope, duration; annex names not modelled"),
    "32024R2642": ("formalised", "Sanctions/RussiaRegimes", "Russia's destabilising activities: tangible assets, Annex IV transactions and broadcasting bans, asset freeze with derogations, humanitarian exemption and silence rule, reporting, circumvention, liability, no-claims, review, scope, duration; annex names not modelled"),
    "32025R0968": ("formalised", "Sanctions/RussiaRegimes", "implementing 2024/2642: replacement of one listing entry, modelled with the parent regime"),
    "32025R1894": ("formalised", "Sanctions/RussiaRegimes", "implementing 269/2014: entries updated and deleted, entry into force and renewal, modelled with the Sanctions/AssetFreeze listings"),
    "32025R2600": ("formalised", "Sanctions/RussiaRegimes", "Art. 122 TFEU immobilisation of Central Bank of Russia assets: transfer prohibition, reporting, safeguards, review and cessation conditions"),
    "32015R0735": ("formalised", "Sanctions/AfricaB", "South Sudan: arms-related services ban and derogations, UN and autonomous asset freezes, humanitarian exemption, derogations with Sanctions Committee conditions, crediting, reporting, circumvention, liability, no-claims, review, scope; annex names not modelled"),
    "32015R1755": ("formalised", "Sanctions/AfricaB", "Burundi asset freeze: criteria, humanitarian exemption and authorisation, derogations, crediting, reporting, circumvention, liability, no-claims, review, duration, scope; list empty since 2025/1940"),
    "32017R1770": ("formalised", "Sanctions/AfricaB", "Mali asset freeze: criteria, humanitarian exemption and authorisation, derogations including diplomatic missions, information duty, crediting, reporting, circumvention, liability, no-claims, review, duration (14 December 2026 pending renewal), scope; annex names not modelled"),
    "32023R2406": ("formalised", "Sanctions/AfricaB", "Niger asset freeze: criteria, humanitarian exemption and authorisation, derogations including diplomatic missions, reporting by listed persons, circumvention, liability, no-claims, review, duration, scope; list empty"),
    "32012R0377": ("formalised", "Sanctions/AfricaB", "Guinea-Bissau asset freeze: criteria, humanitarian exemption, derogations (prior lien rule, no prior-contract derogation), crediting, reporting, circumvention, liability, review, scope; list empty since 2025/1933"),
    "32011R0101": ("formalised", "Sanctions/AfricaB", "Tunisia misappropriation freeze: criteria, deceased persons, humanitarian exemption and authorisation, derogations, crediting, reporting and information sharing with Tunisia, circumvention, liability, review, duration, scope; annex names not modelled"),
    "32001R2580": ("formalised", "Sanctions/Terrorism", "EU terrorist list as rewritten by Reg 2026/456: asset freeze with ownership and control, competent-authority listing criteria and associates, derogations, humanitarian exemption (until 22 February 2027) and deemed grant, circumvention, reporting, liability, no-claims, listing and six-monthly review, scope; annex names not modelled"),
    "32016R1127": ("formalised", "Sanctions/Terrorism", "former list act of Reg 2580/2001 (in force 14 July 2016, repealed 29 January 2017), modelled with the parent regime; names not modelled"),
    "32023R2765": ("formalised", "Sanctions/Terrorism", "addition of two persons to the Reg 2580/2001 list, spent from 16 January 2024, modelled with the parent regime; names not modelled"),
    "32002R0881": ("formalised", "Sanctions/Terrorism", "UN ISIL/Al-Qaida list: asset freeze of Annexes I and Ia, making-available ban, humanitarian exemption, Sanctions Committee procedure and time limits, military assistance ban, circumvention, reporting, liability, listing with Kadi review and Ombudsperson background, scope; annex names not modelled"),
    "32016R1686": ("formalised", "Sanctions/Terrorism", "autonomous ISIL/Al-Qaeda measures: asset freeze, humanitarian exemption, criteria, listing and 12-month review, derogations, military services ban, circumvention, liability, no-claims, scope, duration; annex names not modelled"),
    "32024R0386": ("formalised", "Sanctions/Terrorism", "Hamas and Palestinian Islamic Jihad: asset freeze, criteria and Politburo presumption, derogations, humanitarian exemption with deemed grant, reporting, circumvention, liability, no-claims, listing and review, scope, duration; annex names not modelled"),
    "32011R0753": ("formalised", "Sanctions/Terrorism", "UN 1988 Taliban list: technical assistance ban, asset freeze and Afghanistan humanitarian exemption, criteria, Committee derogations, liability, reporting, listing and UN delisting, scope; annex names not modelled"),
    "31997R1103": ("formalised", "Economy/Euro", "euro conversion: six-significant-figure rates, no rounding of rates, no inverse rates, triangulation via the euro, rounding to the nearest cent, continuity of instruments; round-trip theorems and counterexamples"),
    "31998R0974": ("formalised", "Economy/Euro", "introduction of the euro as amended up to 2025/1408: participating Member States, adoption and changeover dates including Bulgaria, transitional and phasing-out periods, legal tender, dual circulation, 50-coin rule, free exchange, national-currency references; redenomination only in part"),
    "31998R2866": ("formalised", "Economy/Euro", "all 21 irrevocable conversion rates as amended up to 2025/1409, six significant figures"),
    "32004R2182": ("formalised", "Economy/Euro", "medals and tokens similar to euro coins: reference band, similar designs, exemptions, authorisation, spent transitional rules"),
    "32014R0729": ("formalised", "Economy/Euro", "euro coin denominations and technical specifications, commemorative face value, design change rules, approval timeline"),
    "32012R0651": ("formalised", "Economy/Euro", "issuance of euro coins: face-value issuance and the 5 % exception, commemorative coins and volume ceilings, collector coins"),
    "32011R1214": ("formalised", "Economy/Euro", "professional cross-border transport of euro cash by road: scope, licence, staff and training, transport options and staffing, arrangements, penalties, emergency measures, pay, review dates; annex technical specifications not modelled"),
    "32021R0840": ("formalised", "Economy/Euro", "Pericles IV: period, envelope EUR 6 193 284, co-financing, eligible entities, evaluation and delegation dates"),
    "32012R0236": ("formalised", "Finance/Markets", "Short Selling Regulation as amended: net short positions, notification and publication thresholds, sovereign thresholds, deadlines and records, cover and locate rules, sovereign CDS, buy-in, exemptions, emergency measures, circuit breaker, ESMA intervention"),
    "32014R0909": ("formalised", "Finance/Markets", "CSDR as amended by 2023/2845 and 2025/2075: book-entry dates, T+2 and T+1 from 11 October 2027, cash penalties, fail days and exclusions, mandatory buy-in (not activated), sanction minima"),
    "32010R1092": ("formalised", "Finance/Markets", "ESRB as amended by 2019/2176 and 2025/2088: General Board and Steering Committee composition, chair, incompatibilities, voting, majorities and quorums, warnings and recommendations, act-or-explain follow-up, review dates"),
    "32015R0081": ("formalised", "Finance/Markets", "Single Resolution Fund ex ante contributions: initial-period blend of methods (spent after 2023), deduction, irrevocable payment commitments, call and cancellation, small-institution lump sums, normal method"),
    "32013R0549": ("formalised", "Statistics/NationalAccounts", "ESA 2010 as amended by 2023/734: articles (versions, own-resources rule, derogations, delegation and review) and the Annex B transmission programme (all tables, periodicity, deadlines, first periods, metadata, regional exemptions, consistency); Annex A methodology only for FISIM and uncollectable taxes"),
    "32009R0479": ("formalised", "Statistics/NationalAccounts", "excessive deficit procedure reporting: debt definition, consolidation, nominal value, currency conversion, April and October notifications, budget years, revisions crossing the reference values, methodological visits, publication and reservations"),
    "32016R0792": ("formalised", "Statistics/NationalAccounts", "HICP and related indices: deadlines including the flash estimate and weights, significance and comparability thresholds, exempt sub-indices, 2015 and 2025 reference periods, Laspeyres bounds, ECOICOP 2 divisions"),
    "32007R1445": ("formalised", "Statistics/NationalAccounts", "purchasing power parities: frequencies, publication and cut-off, corrections and revisions, financing cap, assessments, basic headings, EKS transitivity"),
    "32021R0523": ("formalised", "Programmes/Investment", "InvestEU as amended by 2024/795 and 2025/2005: EU guarantee and its parts, Annex I with the 15 % departure, EIB portion and contribution, provisioning and review, Member State compartment, contract deadlines, SME and small mid-cap, eligibility, EIF capital, evaluations"),
    "32015R1017": ("formalised", "Programmes/Investment", "EFSI: guarantee and payment caps, EIF limits, guarantee fund target and report, replenishment, investment period and contract deadline, climate target, combination with InvestEU"),
    "32021R0240": ("formalised", "Programmes/Investment", "Technical Support Instrument: envelope, request deadline and circumstances, grant eligibility and rate, special measures, evaluations, transition from the SRSP"),
    "32021R1229": ("formalised", "Programmes/Investment", "Just Transition public sector loan facility: budget sources, technical assistance and advisory caps, grant-to-loan caps, national shares and competitive calls, eligibility, applicants, reduction rule, reporting dates"),
    "32024R1449": ("formalised", "Programmes/Investment", "Western Balkans Reform and Growth Facility: budget split, provisioning, WBIF floor, climate share, pre-financing, preconditions, release, reduction and decommitment, allocation key, time limits"),
    "32021R1696": ("formalised", "Programmes/Investment", "extension of Pericles IV to non-euro Member States: euro membership by date, retroactive application, eligible authorities"),
    "32023R1114": ("formalised", "Finance/MiCA", "MiCA: token categories, offers and white paper exemptions, asset-referenced token authorisation, own funds, reserve and the means-of-exchange cap, significance of ARTs and EMTs, e-money tokens, crypto-asset service providers (routes, capital, timelines, passport), market abuse, penalties, transitional rules; white paper annexes and RTS by reference"),
    "32023R2859": ("formalised", "Finance/MiCA", "European single access point as amended by 2024/1760 and 2024/3005: dates, phase of each sectoral act, no early submission, voluntary submission, formats and validations, retention, free access and fees, availability, review and postponement"),
    "32013R0472": ("formalised", "Economy/EuroSurveillance", "enhanced surveillance, monitoring periods, macroeconomic adjustment programmes, post-programme surveillance (75 % rule), reverse qualified majority, the 2026 specific assessment and suspension, voting; both versions around 2026/2669; not the economic dialogue"),
    "32013R0473": ("formalised", "Economy/EuroSurveillance", "common budgetary timeline, draft budgetary plans and Commission opinion deadlines, excessive deficit reporting, economic partnership programmes, independent bodies, link with 472/2013, delegation and review; both versions around 2026/2668"),
    "31993R3603": ("formalised", "Economy/EuroSurveillance", "monetary financing prohibition definitions: public sector and public undertakings, overdrafts and credit facilities, intraday credit, cheque float, coins, IMF obligations, the Art. 123(2) TFEU exception, secondary-market safeguards; spent transitional parts noted"),
    "31993R3604": ("formalised", "Economy/EuroSurveillance", "privileged access prohibition: measures establishing privileged access, exceptions, prudential considerations, public undertakings, financial institutions"),
    "31988L0361": ("formalised", "Economy/Capital", "capital movements Directive (superseded by Art. 63 TFEU, spent in part): Annex I nomenclature and explanatory notes, short-term operations and protective measures, transitional regimes, Arts. 64 to 66 TFEU"),
    "31996R2271": ("formalised", "Economy/Capital", "blocking statute as amended by 2018/1100: annexed acts, persons covered, 30-day information duty, non-recognition, prohibition and authorisation, Bank Melli, damages, delegation calendar"),
    "32002L0047": ("formalised", "Economy/Capital", "Financial Collateral Directive as amended, with 2025/1 from 30 January 2027: scope and options, provision, realisation and appropriation, right of use, title transfer, close-out netting, resolution carve-out, insolvency rules, governing law"),
    "32018R1672": ("formalised", "Economy/Capital", "cash controls: definition of cash, EUR 10 000 declaration, unaccompanied cash disclosure, ex officio declaration, temporary detention, transmission, retention, evaluation, application dates"),
    "32003R1210": ("formalised", "Economy/Capital", "Iraq restrictive measures: asset freeze and humanitarian exemption, derogations, release and transfer to the successor arrangements to the Development Fund for Iraq, cultural property, spent articles, circumvention, liability, scope"),
    "32019R2088": ("formalised", "Finance/SustainableFinance", "SFDR: adviser exemption, sustainable investment definition, entity-level principal adverse impacts (500 employees), Art. 6, 8 and 9 product classification and disclosures, dates, ESG rating and ESAP provisions"),
    "32020R0852": ("formalised", "Finance/SustainableFinance", "Taxonomy Regulation: six objectives and dates, alignment (substantial contribution, DNSH, minimum safeguards, screening criteria), transitional and enabling activities, Art. 8 KPIs and scope after Omnibus I, product proportions and statements"),
    "32024R3005": ("formalised", "Finance/SustainableFinance", "ESG rating activities: scope, routes to operate, small provider regime, authorisation timeline and withdrawal, recognition, separation of activities, fines and periodic penalties, ESMA fees, transitional regime"),
    "32002R0332": ("formalised", "Economy/Assistance", "balance-of-payments facility as amended: ceiling history (EUR 12, 25, 50 billion), eligibility of non-euro Member States, initiative, consultation, grant conditions, instalments, refinancing limits, transfer dates, review"),
    "32010R0407": ("formalised", "Economy/Assistance", "EFSM as amended by 2015/1360: own resources margin (no legal EUR 60 billion ceiling), eligibility, loan or credit line, decision contents, compensation of non-euro Member States, reviews, transfer dates"),
    "32021R0241": ("formalised", "Economy/Assistance", "Recovery and Resilience Facility as amended by REPowerEU and STEP: amounts, phases and deadlines, eligibility dates, allocation caps and Annex IV tables, assessment ratings, contribution, climate and digital targets, pre-financing, loans and the 6.8 % GNI cap, suspension, payments; allocation key formulas not modelled"),
    "32025R0535": ("formalised", "Economy/Assistance", "Moldova Reform and Growth Facility: amounts and provisioning, earmarks, pre-financing, eligibility, release, withholding and reduction, deadlines, publication threshold, loan maturity"),
    "32024R1263": ("formalised", "Economy/FiscalRules", "preventive arm: reference trajectory and technical information, plan and adjustment periods (4 to 7 years), debt sustainability and deficit resilience safeguards, plan cycle and time limits, non-compliance, control account, general and national escape clauses including the 2025 defence activation, fiscal institution opinions, reviews; debt sustainability methodology not modelled"),
    "31997R1467": ("formalised", "Economy/FiscalRules", "excessive deficit procedure as amended by 2024/1264: exceptional and temporary excess, debt criterion, relevant factors, time limits, effective action, 0.5 % structural benchmark, corrective path, notice, sanctions, abeyance, abrogation, fines"),
    "32011R1176": ("formalised", "Economy/FiscalRules", "macroeconomic imbalance procedure: alert mechanism with the Commission's scoreboard thresholds, in-depth review as input, excessive imbalance procedure and corrective action plans, time limits, reverse qualified majority, review dates"),
    "32009R0663": ("formalised", "Economy/Misc", "European Energy Programme for Recovery as amended by 1233/2010 and 2018/1999: envelope and split, Annex I project amounts, eligibility, CCS conditions, aid ceilings, deadlines, financing facility caps and access conditions; award criteria not modelled"),
    "32013R0055": ("formalised", "Economy/Misc", "extension of the euro-cash transport Regulation 1214/2011 between the euro-adoption decision and the changeover: entry into force, windows for Latvia (never applied), Lithuania, Croatia, Bulgaria"),
    "32009L0119": ("formalised", "Energy/OilAndMethane", "emergency oil stocks as amended by 2018/1581 and 2018/1999: crude oil equivalent methods, 90-day and 61-day obligation, reference year, countable stocks, specific stocks, central stockholding entities and delegation, reporting deadlines; the 2026 repeal proposal is described only"),
    "31994L0063": ("formalised", "Energy/OilAndMethane", "Stage I petrol VOC: phase-in timetable (spent 2004) with derogations, small terminal and station exclusions, target reference values, Annex limits and measurement, loading conditions"),
    "32009L0126": ("formalised", "Energy/OilAndMethane", "Stage II petrol vapour recovery as amended by 2014/99: which stations are covered and when, size thresholds, 85 % capture efficiency, vapour/petrol ratio, tests and automatic monitoring"),
    "32024R1787": ("formalised", "Energy/OilAndMethane", "methane emissions in the energy sector: leak detection and repair, venting and flaring, inactive wells, coal mines, importer requirements with the pending 2026 postponement for comparison, penalties and inspections; transparency database and annex contents not modelled"),
    "32009L0125": ("formalised", "Energy/Products", "Ecodesign Directive as retained by Art. 79 ESPR: transitional regime by product group, purpose and date (legacy groups to 31 December 2026, technical amendments to 2030, market surveillance until measures are repealed), Art. 15(2) criteria, documentation"),
    "32017R1369": ("formalised", "Energy/Products", "energy labelling: A-G scale, rescaling triggers, empty top classes, review deadlines, statutory rescaling dates, label changeover, EPREL duties and retention"),
    "32024R1781": ("formalised", "Energy/Products", "ESPR: scope, SME sizes, destruction ban for unsold apparel and footwear with the 2026/296 derogations, disclosure, digital product passport essentials, application dates, working plan, self-regulation, green public procurement, transition; product-specific requirements are delegated acts"),
    "32020R0740": ("formalised", "Energy/Products", "tyre labelling: scope, fuel efficiency and wet grip classes for C1, C2 and C3, noise classes, snow and ice pictograms, EPREL registration and retention, label size"),
    "32017R1938": ("formalised", "Energy/Gas", "security of gas supply as amended up to 2025/1733, 2026/261 and 2026/146: protected customers, N-1 formula and exceptions, supply standard, storage targets with the 1 October to 1 December window, deviations, caps and the 2027 sunset, crisis levels and Union emergency, solidarity timetable and compensation, contract notification; not plan contents"),
    "32024R1789": ("formalised", "Energy/Gas", "gas and hydrogen networks: tariff discounts and compensation, storage and LNG discount, hydrogen contracts and tariffs, financial transfers, Russia and Belarus capacity limits, demand aggregation and Russian exclusion, ENNOH membership, exemptions, dates; not network codes"),
    "32024L1788": ("formalised", "Energy/Gas", "gas and hydrogen market Directive: dates, 2049 limit on unabated fossil gas contracts, switching and fees, comparison tools, regulated prices and price crisis, unbundling models, hydrogen unbundling and negotiated access, derogations, 70 % low-carbon threshold; not certification, regulators or billing"),
    "32000L0084": ("formalised", "Energy/OldRegs", "summer time: last Sunday of March and October at 01:00 UTC for any year, proved Sundays, clock changes, simultaneity across Member States, overseas exclusion, five-year timetables; pending abolition proposal described only"),
    "31995R2964": ("formalised", "Energy/OldRegs", "crude oil registration: reportable imports and deliveries, characteristics, monthly reporting and forwarding deadline, weighted aggregation, three-undertaking confidentiality rule"),
    "31999R2587": ("formalised", "Energy/OldRegs", "Euratom Art. 41 investment notification: Annex thresholds, communication, declaration and voluntary cases, cost, time limit, application date"),
    "31963R0007": ("formalised", "Energy/OldRegs", "Euratom Arbitration Committee: composition, candidates and ballots, acceptance and deprivation, board formats, time limits for naming and replacing arbitrators, language rule, procedure, appeal"),
    "32019L0944": ("formalised", "Energy/Electricity", "electricity market Directive as amended by 2024/1711: price-change notice, fixed-price and dynamic contracts, switching and fees, energy sharing, supplier of last resort, protection from disconnection, price interventions and the price crisis declaration, unbundling"),
    "32019R0943": ("formalised", "Energy/Electricity", "electricity market Regulation as amended by 2024/1747: balancing capacity, intraday gate closure, imbalance settlement, bidding zones, 70 % cross-zonal capacity and trajectory, two-way CfDs, capacity mechanisms and CO2 limits; not network codes, RCCs, ENTSO-E or tariffs"),
    "32019R0941": ("formalised", "Energy/Electricity", "risk-preparedness: crisis scenarios, seasonal adequacy, risk-preparedness plans and their cycle, early warning and crisis declaration, assistance and fair compensation, last-resort measures, ex post report, Cyprus"),
    "32023L1791": ("formalised", "Energy/Efficiency", "Energy Efficiency Directive recast as amended by 2024/1788: Union 2030 targets, national contribution formula and correction, public sector 1.9 %, 3 % public building renovation, energy savings obligation rates and cumulative savings, carry-over, energy poverty share, energy audits and management systems, data centres, dates; not heating and cooling or metering and billing"),
    "32024L1275": ("formalised", "Energy/Efficiency", "Energy Performance of Buildings Directive recast: zero-emission building and life-cycle GWP dates, minimum energy performance standards and the residential trajectory, exemptions, solar obligations, recharging points and bicycle spaces, fossil boiler incentives, EPC classes and validity, inspections, dates; methodology annexes and renovation plans described only"),
    "32008R1099": ("formalised", "Energy/Statistics", "energy statistics as amended up to 2024/264: data sources, frequencies, every annual, monthly and short-term deadline by version of the Annexes, 2024 items and thresholds, dissemination, quality reports, Cyprus exemptions, derogation decisions"),
    "32016R1952": ("formalised", "Energy/Statistics", "gas and electricity price statistics: household gas exemption, reference periods, three-month transmission, quality reports, dissemination, derogations, consumption bands, price components and taxation levels"),
    "32011R1227": ("formalised", "Energy/REMIT", "REMIT as amended by 2024/1106 and 2024/1789: wholesale energy products, inside information, insider trading and exemptions, disclosure and delay, market manipulation, reporting, registration and third-country representatives, IIP and RRM authorisation, suspicious transaction reports, ACER investigations and periodic penalties, fines; not monitoring or information sharing"),
    "32018R1999": ("formalised", "Energy/Governance", "Governance Regulation as amended up to RED III: national energy and climate plan cycle, recommendation deadlines, update ratchet, long-term strategies, progress reports and assessments, renewable reference points, Annex II formula, gap-filling, Commission recommendations"),
    "32022R0869": ("formalised", "Energy/Governance", "TEN-E: corridors and areas, infrastructure categories, PCI and PMI criteria and thresholds, Union list cycle, delays, permit granting (42 months and extensions), cross-border cost allocation, CEF eligibility, transitions"),
    "31993R1493": ("formalised", "Energy/Nuclear", "shipments of radioactive substances: scope with the 1994 waste cut-off, prior declaration for sealed sources, multi-shipment declarations and three-year validity, quarterly returns and their contents, dates"),
    "32021R0100": ("formalised", "Energy/Nuclear", "Kozloduy, Bohunice and JRC decommissioning 2021-2027: envelope and split, redistribution, co-financing caps, eligibility, JRC liability transfer, evaluations, transition"),
    "32021R0101": ("formalised", "Energy/Nuclear", "Ignalina decommissioning 2021-2027: envelope EUR 552 m, 86 % Union cap, priorities, exclusions, evaluations, transition"),
    "32025R1304": ("formalised", "Energy/Nuclear", "Euratom Research and Training Programme 2026-2027: envelope and split, administrative cap, association, IPR derogations, cumulative funding, evaluation, audits, repeal of 2021/765 and transition"),
    "31992L0083": ("formalised", "Tax/Excise", "alcohol excise structures as amended by 2020/1151: classification of every category, degree Plato rules and categories, all reduced rates for small and cooperating producers, low strength and regional cases, exemptions with foodstuff limits, denaturing procedure"),
    "31992L0084": ("formalised", "Tax/Excise", "alcohol minimum rates: EUR 550 per hl of pure alcohol with the EUR 1 000 standstill, beer, wine, intermediate products, duty computation, regional derogations, currency rule"),
    "32003L0096": ("formalised", "Tax/Excise", "Energy Taxation Directive: Annex I minimum levels by date, level of taxation, commercial gas oil, exemptions and reductions, energy-intensive businesses, exclusions, mixed use, biofuel relief, Art. 19 authorisations; the recast proposal is described only"),
    "31995L0060": ("formalised", "Tax/Excise", "fiscal marking of gas oil and kerosene: marking obligation and exceptions, Euromarker levels under 2022/197, road-use offence, review date"),
    "32020L0262": ("formalised", "Tax/Excise", "general arrangements for excise: dates and transition, release for consumption, losses and destruction, irregularities, movements under suspension and the report of receipt, guarantees, duty-paid movements and distance selling, guide levels, exemptions, tax-free shops"),
    "32008L0009": ("formalised", "Tax/VATAdmin", "VAT refund Directive as amended by 2010/66: scope and forwarding filter, pro rata, expense codes and copy thresholds, periods and EUR 400/50 minimums, 30 September deadline (Elsacom), decision in 4, 6 or 8 months, payment in 10 working days, interest, adjustments"),
    "32010R0904": ("formalised", "Tax/VATAdmin", "VAT cooperation as amended up to 2025/517 and 2026/1743: reply time limits, refusal grounds, other time limits, CESOP collection, transmission and retention, Eurofisc, EPPO and OLAF access dates"),
    "32011R0282": ("partial", "Tax/VATAdmin", "VAT Implementing Regulation as amended up to 2025/518: place of establishment and fixed establishment, customer status and location, electronic-services presumptions, electronically supplied services, platforms, transport proof, OSS and IOSS procedure; not the particular service rules, exemptions or investment gold"),
    "31986L0560": ("formalised", "Tax/OldIndirect", "Thirteenth VAT Directive read with 2006/112 Arts. 170, 171, 171a, 368, 369x: non-establishment and permitted local supplies, qualifying uses, reciprocity and tax representative options, national time limit and minimum, exclusions, no conditions more favourable than 2008/9, special-scheme disapplication"),
    "32008L0007": ("formalised", "Tax/OldIndirect", "indirect taxes on the raising of capital: capital companies, contributions of capital, restructuring, prohibitions, permitted duties and non-discrimination, capital duty standstill and ratchet (1 % cap), taxing rights, basis of assessment, exclusions and exemptions, fees after Fantask, clearance services"),
    "32015L0849": ("formalised", "Finance/AMLD", "AMLD4 as amended by 2018/843, 2019/2177, 2023/1113 and 2024/1640 Art. 74 (repealed from 10 July 2027): obliged entities and thresholds, CDD triggers with linked operations, e-money derogation, beneficial ownership, PEPs, enhanced due diligence and high-risk third countries, reliance, register access after WM and Sovim, retention periods, sanction floors, AMLR comparison; not FIUs or cooperation"),
    "32015R0751": ("formalised", "Finance/InterchangeFees", "Interchange Fee Regulation: scope and limited-use exclusions, Chapter II exclusions (commercial cards, cash withdrawals, three party schemes), three party schemes treated as four party (C-304/16) and the spent 3 % exemption, cross-border and domestic transactions and point of sale, 0.2 % debit and 0.3 % credit caps, domestic options (lower percentage with fixed maximum, EUR 0.05 flat fee with the scheme-wide proviso, spent weighted average), reference periods, anti-circumvention via net compensation, licensing, separation of scheme and processing, co-badging and brand choice, unblending, honour all cards, steering, information to payees, authorities, penalties and redress, universal cards, review and application dates"),
    "32021R1230": ("formalised", "Finance/CrossBorderPayments", "Cross-border payments Regulation (codification of 924/2009) as amended by 2024/886: scope in euro and opted-in currencies with the 14-day extension, equal charges for cross-border and national payments, the instant credit transfer exception of Art. 3(5) from 9 January 2027, currency conversion mark-up over ECB reference rates in basis points, ATM and point-of-sale disclosures, monthly electronic messages with opt-out, online credit transfer estimates, IBAN and BIC and the charges for payments without IBAN, balance of payments reporting, redress and penalties, correlation table, dates"),
    "32016L1164": ("formalised", "Tax/ATAD", "ATAD as amended by 2017/952: interest limitation with all options and carry-forward regimes, exit taxation, GAAR, CFC rules (control, low tax, models A and B, exclusions, inclusion), hybrid and reverse hybrid mismatches, application dates"),
    "32017L1852": ("formalised", "Tax/ATAD", "tax dispute resolution: complaint and acceptance, mutual agreement procedure (2 + 1 years), Advisory Commission (routing, 50/120 days, court referral, composition), opinion and final decision, costs, scope"),
    "32011L0096": ("formalised", "Tax/DirectTax", "Parent-Subsidiary Directive: parent status, holding period (Denkavit), anti-abuse rule, no withholding, exemption or credit, hybrid loans, 5 % costs, liquidation"),
    "32003L0049": ("formalised", "Tax/DirectTax", "Interest and Royalties Directive: association, beneficial ownership (Danish cases), exclusions, arm's length, procedure deadlines, spent Art. 6 transition"),
    "32009L0133": ("formalised", "Tax/DirectTax", "Merger Directive: operations and 10 % cash limit, deferral and carry-over, losses, shareholders, permanent establishments, anti-abuse, SE seat transfer"),
    "32007L0074": ("formalised", "Tax/Exemptions", "travellers from third countries: EUR 300/430 thresholds, under-15 option, no splitting of items, tobacco and alcohol limits with aggregation and the air-traveller option, under-17 bar, fuel, de minimis, conversion"),
    "32006L0079": ("formalised", "Tax/Exemptions", "small non-commercial consignments: EUR 45 and qualification conditions, quantitative limits, national reductions, exclusion in entirety, conversion rounding"),
    "32009L0132": ("partial", "Tax/Exemptions", "transfer of residence, marriage, inheritance, transfer of activities, fuel and lubricants, printed matter limits, returning workers; Title IV EUR 10/22 deleted from 1 July 2021; not the charitable, scientific, trade-fair or international-relations titles in detail"),
    "32009L0055": ("formalised", "Tax/Exemptions", "personal property between Member States: scope, prior-use periods, 185-day normal residence, transfer and secondary residence windows, 12-month disposal ban, marriage, inheritance"),
    "31983L0182": ("formalised", "Tax/Exemptions", "temporary importation of means of transport: scope, commercial vehicles, private and business use, 6 or 7 months in any 12, commuters and students, normal residence, Danish derogation, security refund"),
    "32025L0050": ("formalised", "Tax/Faster", "FASTER: scope and small-market option, eTRC, national registers of certified financial intermediaries, reporting, relief at source, quick refund and standard refund, exclusions, late interest, dates"),
    "32021R0847": ("formalised", "Tax/Faster", "Fiscalis 2021-2027: envelope, taxes covered, eligible actions and IT cost split, association, grants without call, co-financing up to 100 %, reporting dates, evaluations, delegation, transition"),
    "32012R0389": ("formalised", "Tax/ExciseCooperation", "excise administrative cooperation as amended by 517/2013, 2020/261, 2021/774 and 2023/246: liaison offices, request time limits, presence of officials, simultaneous controls, notification, mandatory and spontaneous exchange, registers and SEED, retention, refusal grounds, use limits, statistics"),
    "32017R1001": ("formalised", "IP/TradeMark", "EUTM Regulation as amended by 2023/2411: absolute and relative grounds, filing, priority and seniority, opposition, continuation and restitutio, duration and renewal with grace and surcharge, Annex I fees, genuine use and revocation, proof of use, invalidity, acquiescence, infringement and limits, appeals, jurisdiction, conversion; not collective and certification mark specifics or the Madrid procedure"),
    "32015L2436": ("formalised", "IP/TradeMark", "Trade Marks Directive: absolute and relative grounds with Member State options, acquiescence, use and the non-use defence, revocation, opposition and cooling-off, administrative revocation and invalidity procedure, duration and renewal, transposition dates"),
    "32012R0386": ("formalised", "IP/TradeMark", "Observatory Regulation: tasks and activities, exclusion of individual operations, meetings and representation, dates"),
    "32013L0034": ("partial", "Company/Accounting", "Accounting Directive as amended up to Omnibus I 2026/470: size categories with the 2023/2775 thresholds and the two-consecutive-years rule, groups, exemptions, consolidation exemptions, publication deadline, sustainability reporting scope and phase-in (CSRD, stop-the-clock, EUR 450 m and 1 000 employees from 2027), third-country reports, payments to governments, public country-by-country reporting; not the layouts, valuation rules or note contents"),
    "32017L1132": ("formalised", "Company/CompanyLaw", "company law Directive as amended by 2019/1151, 2019/1023, 2019/2121, 2021/23, 2025/1 and 2025/25: versions by date, online formation, branches, registers, capital (EUR 25 000 minimum, contributions in kind, distributions, serious loss, own shares, authorised capital, pre-emption, reductions, majorities), domestic mergers and divisions, cross-border conversions, mergers and divisions (timeline, approval band, exit rights, creditor protection, certificates, employee participation, validity)"),
    "32009L0102": ("formalised", "Company/CompanyLaw", "single-member private limited companies as amended by 2013/24 and 2025/25: Annex I types for all Member States, definition, disclosure under both regimes, decisions and contracts"),
    "32006L0116": ("formalised", "Copyright/TermAndRights", "Term Directive as amended by 2011/77: life + 70 with joint, anonymous, collective works, instalments, songs and films, related rights with use-it-or-lose-it, supplementary remuneration and clean slate, calculation from 1 January, application in time incl. the 1962/1963 cut-off"),
    "32006L0115": ("formalised", "Copyright/TermAndRights", "Rental and Lending Directive: rental and lending, rightholders and exclusions, unwaivable equitable remuneration, public lending derogation and e-lending, related rights, single equitable remuneration, limitations, application in time"),
    "32001L0084": ("formalised", "Copyright/TermAndRights", "Resale Right Directive: scope and gallery exemption, original works, threshold, degressive rates, 5 % option and EUR 12 500 cap, beneficiaries and reciprocity, term and heirs derogation, information right"),
    "32009L0024": ("formalised", "Copyright/TermAndRights", "Computer Programs Directive: protected expression, authorship and employee programs, restricted acts and exhaustion, exceptions, decompilation, nullity of contrary contract terms"),
    "31985R2137": ("formalised", "Company/EEIG", "EEIG (never amended): purpose and prohibitions incl. 500 employees, cross-border membership and the 20-member option, contract and name (C-402/96), applicable law and official address, transfer, registration and publication, votes and unanimity, managers, profits and losses, unlimited joint and several liability with subsidiarity, five-year limitation, withdrawal, expulsion, winding up, dates"),
    "32012R1257": ("formalised", "IP/UnitaryPatent", "unitary effect conditions, territorial scope frozen at registration with the 18 UPCA states, effects and exhaustion, property law Art. 7, licences of right, request and its examination, renewal fee table, due dates, grace period with 50 % additional fee, lapse, 50 % split, reports, dates"),
    "32012R1260": ("formalised", "IP/UnitaryPatent", "no further translations, dispute translations and language choice, good faith, compensation scheme (EUR 500, co-owners, transfers, false declaration), transitional translation requirements, evaluations from 2029, lapse of the transitional period on 31 May 2035, dates"),
    "32001L0029": ("formalised", "Copyright/InfoSoc", "InfoSoc Directive as amended by 2017/1564 and 2019/790: rights, communication to the public with the CJEU criteria and hyperlinks, distribution and Union-only exhaustion, the closed list of exceptions with conditions, Infopaq conditions, private copying, quotation, parody and pastiche (Pelham II), three-step test, technological measures, rights management information, injunctions, application in time"),
    "31993L0083": ("formalised", "Copyright/InfoSoc", "Satellite and Cable Directive as amended by 2019/789: satellite country of origin with encryption and third-country fallbacks, principal director, extended collective licence, transitional rules, cable retransmission definition, statutory licences, mandatory collective management and deemed mandate, mediation, negotiation bodies"),
    "32019L1023": ("formalised", "Company/Restructuring", "Restructuring and Insolvency Directive (never amended): scope, practitioner, stay of enforcement Arts. 6-7, classes and majorities Art. 9, best-interest test and confirmation Art. 10, cross-class cram-down with relative and absolute priority Art. 11, protected transactions, discharge and disqualification Arts. 20-24, data Art. 29, company-law derogations, transposition and review dates"),
    "32026R2537": ("partial", "Company/Restructuring", "Art. 29 data form: first reference year, 5 % sample minimum, 17 July 2022 cut-off; the form itself not modelled"),
    "32004L0048": ("formalised", "IP/Enforcement", "IPRED (never amended): scope, standing, presumption of authorship, evidence and its preservation with the 20 working days/31 calendar days rule, right of information (Constantin Film, Coty), provisional measures (asset freeze, intermediaries), corrective measures, damages (lump sum at least the royalty), costs, publication"),
    "32016L0943": ("formalised", "IP/Enforcement", "Trade Secrets Directive (never amended): three criteria, lawful and unlawful acquisition, use and disclosure, exceptions incl. whistleblowing, abuse, 6-year limitation cap, confidentiality in proceedings, provisional measures and revocation, injunctions and royalty cap, damages, publication, sanctions"),
    "32006L0043": ("formalised", "Company/Audit", "Statutory Audit Directive as amended up to 2026/470: PIE definition, audit firm approval and 75 % cap, training and experience, independence time limits, file closure, sustainability assurer prohibited services, reviewer cooling-off, sanctions, shareholder thresholds, audit committee, third-country transition, limited assurance deadline, delegated acts"),
    "32014R0537": ("formalised", "Company/Audit", "PIE Audit Regulation as amended by 2022/2464 and 2023/2869: contingent fees, 70 % non-audit services cap, 15 % fee dependence, prohibited non-audit services, Member State derogation, selection procedure and SME exemption, engagement duration with extensions to 20/24 years and the exceptional two years, cooling-off, key partner rotation, transparency, inspections, transitional rules, dates"),
    "32011L0007": ("formalised", "Company/LatePayment", "Late Payment Directive (never amended): scope, ECB reference rate per half-year, statutory interest (reference + 8 points) computed day by day, default triggers, B2B and public payment and acceptance periods with the 60-day cap, instalments, EUR 40 compensation and excess costs, grossly unfair terms, recovery period, transition; CJEU case law"),
    "32017L1564": ("formalised", "Copyright/Marrakesh", "Marrakesh Directive: works, beneficiary persons and authorised entities, permitted uses, integrity, three-step test, TPMs, no contractual override, compensation schemes, internal market circulation, obligations of authorised entities, the InfoSoc Art. 5(3)(b) option, dates"),
    "32017R1563": ("formalised", "Copyright/Marrakesh", "Marrakesh Regulation: export to and import from Treaty parties, circulation of imported copies, obligations of authorised entities, review and application dates"),
    "32022R2560": ("formalised", "Competition/ForeignSubsidies", "foreign subsidy Arts. 3 and 16(3), Art. 4(2), (3) presumptions over rolling three-year periods (EUR 4 m; EUR 200 000 per third country), Art. 5 categories, decisions, fines and periodic penalties, notifiable concentrations, call-in, standstill and time limits, procurement thresholds, notifications and declarations, time limits and award, limitation Art. 38, delegated-act ranges, review and transitional dates"),
    "31965R0019": ("formalised", "Competition/BlockExemptions", "empowerment for vertical agreements and licences (parties, levels), content, period, parallel networks, draft and consultation; BERs in force: Vertical 2022/720 (30 % with two years' grace, hardcore and excluded restrictions, non-compete 5 years), Motor vehicles 461/2010 to 2028, Technology transfer 2026/877 replacing 316/2014 (20/30 %, three years' grace, transition)"),
    "31971R2821": ("formalised", "Competition/BlockExemptions", "empowerment for standardisation, R&D and specialisation, content, period, draft and consultation; R&D BER 2023/1066 (access, joint exploitation, 25 % and 7-year duration with grace, hardcore and excluded restrictions) and Specialisation BER 2023/1067 (20 % incl. captive downstream, grace, hardcore list)"),
    "31991R1534": ("formalised", "Competition/BlockExemptions", "insurance empowerment (categories, confidentiality of registers), content, period, draft and consultation; dormant since IBER 267/2010 expired on 31.3.2017: pools modelled for past periods"),
    "32009R0246": ("formalised", "Competition/BlockExemptions", "liner consortia empowerment (price fixing excluded), five-year period, draft and consultation; dormant since CBER 906/2009 expired on 25.4.2024: thresholds with tolerance, withdrawal notice periods, hardcore list for past periods"),
    "32019L0001": ("formalised", "Competition/ECNPlus", "ECN+: independence and dismissal grounds, inspection powers (C-258/23), remedies, interim measures and commitments, fines with the 10 % floor of the national maximum, parental and association liability, periodic penalties, leniency (immunity, reduction, markers, summary applications, individuals), mutual assistance and cross-border enforcement, limitation, use of information, dates"),
    "32002R2012": ("formalised", "Regional/SolidarityFund", "EU Solidarity Fund as amended by 661/2014 and 2020/461: thresholds for major natural disasters, public health emergencies, regional and neighbouring-country disasters (Art. 2), eligible operations and caps (Art. 3), deadlines, advances and recovery (Arts. 4, 4a, 8, 10), management mode (Art. 5), Commission 2.5 %/6 % aid method and pro-rata reduction, European Solidarity Reserve (MFF Art. 9 as amended by 2024/765)"),
    "32021R1059": ("formalised", "Regional/Interreg", "Interreg 2021-2027: strands, geographical coverage, budget and strand split with transfers, co-financing, thematic concentration, programme approval and amendment, partnership, small project funds, technical assistance, monitoring and reporting, flat rates, audit, pre-financing, recoveries, delegation; CPR Arts. 63(2), 105 and the 2025/1914 mid-term review rules"),
    "32013R1301": ("formalised", "Regional/Funds2014", "ERDF 2014-2020 (continues to apply to 2014-2020 programmes under Art. 15 of 2021/1058): scope and productive investment, exclusions with the CRII+ carve-out, Art. 4 thematic concentration (floors, national compensation, Cohesion Fund counting), 5 % urban, specific allocations, dates"),
    "32013R1300": ("formalised", "Regional/Funds2014", "Cohesion Fund 2014-2020 (continues to apply under Art. 15 of 2021/1058): scope, exclusions compared with the ERDF, EUR 10 bn CEF transfer, investment priorities, eligible Member States (Decision 2014/99/EU), dates"),
    "32013R1299": ("formalised", "Regional/Funds2014", "ETC 2014-2020 (continues to apply under Art. 64 of 2021/1059): components, cross-border eligibility and 150 km rule, resources split and the CPR Art. 92(9) total, transfers, thematic concentration, partnership, reports, technical assistance caps, location limits, time limits, co-financing ceilings"),
    "32015R1588": ("formalised", "Competition/AidEnabling", "State aid Enabling Regulation as amended by 2018/1911: block exemption categories, mandatory content, de minimis power, transparency, validity and adjustment, evaluation, adoption procedure and Advisory Committee; computable rules of the GBER, de minimis 2023/2831 and the ceilings of the other de minimis regulations adopted under it"),
    "32022R2586": ("formalised", "Competition/AidEnabling", "Art. 93 TFEU empowerment for rail, inland waterway and multimodal transport: categories and PSO exclusion, transparency, transitional period, adoption procedure, evaluation; land transport block exemption 2026/562 adopted under it (thresholds, intensities, guarantees, cumulation, publication, evaluation)"),
    "32013R1303": ("formalised", "Regional/CPR2014", "CPR 2014-2020 as amended up to 2024/795 (STEP), closure rules: eligibility period and start dates with CRII, CARE, FAST-CARE, REACT-EU and energy crisis derogations (Arts. 65, 25a, 25b, 92b), accounting years, final interim application, closure documents, acceptance and final balance (Arts. 84, 135, 138, 139, 141), n+3 and closure decommitment (Arts. 86, 87, 136), co-financing caps and special rates (Arts. 90, 120, 25a, 25b, 92b), interim payments at 90 % and 15 % closure flexibility, 2025 cap (Arts. 130, 135(6)), pre-financing (Art. 134), performance reserve (Arts. 20, 22), percentage limits and simplified costs (Arts. 30(5), 67 to 70, 93, 94, 98, 119), thresholds (Arts. 65(8), 122, 123, 131, 148), durability (Art. 71), document availability (Art. 140), corrections and repayment (Arts. 145, 147), financial framework (Arts. 91, 92, 92a, 92b); not financial instruments, major projects, programming content"),
    "32003R1059": ("formalised", "Regional/NUTS", "NUTS Regulation as amended by 2017/2391 (Annexes NUTS 2024 by 2023/674, NUTS 2027 by 2026/195 from 1 Jan 2027): Art. 3(2) population thresholds, class averages, small Member State rule and boundary overlaps, Art. 3(5) non-administrative units and deviations, Art. 2 codes, Extra-Regio and names, NUTS 2024/2027 sizes, Art. 4 LAU dates, Art. 5(2) 1 % test, Art. 5(3) standard deviation test, Art. 5(4) second half and three-year interval (calendar-year reading, reorganisation exception, revisions since 2013), application date and version on a date, Art. 5(5) time series with Implementing Reg 2024/1961, Art. 7a delegation, report and objection periods, Art. 4b typologies with Implementing Reg 2019/1130"),
    "32025R0925": ("formalised", "Regional/BridgeForEU", "BRIDGEforEU: scope Art. 2, obstacle definition Art. 3(1)(2), coordination points and Member State duties Arts. 1(2), 4(4), 6, 7(2), 13(2), file content Art. 8(1), assessment steps and the five ways of Art. 9, information time limits and extension Art. 10, Cross-Border Facilitation Tool routes and eight-month limit Art. 11, outcome and six-month redress Art. 12, review Art. 14, entry into force Art. 15, Annex register codes and field limits"),
    "32008R0452": ("formalised", "Statistics/Education", "education and lifelong learning statistics as amended by 2019/1700: domains before and after 2021 (Art. 3), actions and quality (Art. 4), micro-data (Art. 5), implementing measures, cost-benefit and derogations (Arts. 6, 7), Annex; UOE data sets, reference periods, deadlines, quality report and Annex I tables of Reg. 912/2013; derogations of Decision 2013/472; spent AES 2016 rules (Reg. 1175/2014, Decision 2014/773)"),
    "32007R0862": ("formalised", "Statistics/Migration", "all data sets of Arts. 3 to 7 as amended by 2020/851 (periodicity, deadlines, first reference periods, breakdowns), Art. 2(1)(b), (c) migration test, Art. 4(1) consistency, Art. 7(3), Art. 10 implementing act dates, Art. 11a derogations, Arts. 9a(7) and 12 reports, deletion of Art. 3 from 2028 by 2025/2458"),
    "32013R0912": ("formalised", "Statistics/Education", "UOE: reference periods and deadlines (Art. 3), quality report (Art. 4, Annex II), Annex I tables, ISCED ranges and breakdowns"),
    "32012L0028": ("formalised", "Copyright/OrphanWorks", "Orphan Works Directive: beneficiaries and works covered Art. 1 (incl. broadcasters before 2003, embedded images, Art. 1(3) option), orphan and partially orphan status Art. 2, diligent search Art. 3 and Annex sources, search Member State, mutual recognition Art. 4, end of status Art. 5, permitted uses, revenue cap, attribution and fair compensation Art. 6, application in time Art. 8"),
    "32012R1215": ("formalised", "CivilJustice/", "Brussels Ia: scope, domicile, Art. 7(1), (2), (5), insurance, consumer and employment sections, Art. 24, choice of court, appearance, lis pendens Arts. 29 to 32, related actions, refusal grounds Art. 45 (not the enforcement procedure)"),
    "31971R1182": ("formalised", "Time/Reg1182_71", "Arts. 2 to 5: periods, extension, working days"),
    "32010R1177": ("formalised", "Transport/SeaPassengers", "sea and inland waterway passenger rights: scope and exclusions (Art. 2, Union carrier Art. 3(e)), non-discrimination and no waiver, disabled persons and persons with reduced mobility (refusal grounds, accompanying person, Annex I options, 5 working days for reasons, 48-hour notification, 60-minute presentation, quality standards threshold, mobility equipment), information within 30 minutes, refreshments and accommodation (EUR 80, 3 nights), re-routing or reimbursement beyond 90 minutes within 7 days, compensation of 25 or 50 % by journey band with return halving, EUR 6 cut-off and one-month payment, Art. 20 exemption matrix and cruise exclusions, complaint time limits, dates; not modelled: performing parties, accessibility and information duties, season-ticket arrangements, enforcement bodies"),
    "32004R0261": ("formalised", "AirPassenger/", "scope, cancellation, delay (Sturgeon), compensation, rerouting, care, downgrading, extraordinary circumstances; also as amended by 2026/2202"),
    "32011R0181": ("formalised", "Transport/BusPassengers", "bus and coach passengers: scope by service type, Member State points and the 250 km threshold, reduced sets for short regular and occasional services, Art. 2(4), 2(5), 16(2) and 18 exemptions with their time limits (Art. 2); tickets and non-discriminatory tariffs (Art. 4); performing parties and no waiver (Arts. 5, 6); EUR 220 000 and EUR 1 200 floors and full cost of mobility equipment (Arts. 7, 17); accident assistance and accommodation cap (Art. 8); right to transport, refusal grounds, remedies, companion, 5 working days (Arts. 9, 10); assistance with 36-hour notification and presentation times (Arts. 13, 14); re-routing or reimbursement above 120 minutes, 50 % compensation, payment times (Art. 19); 30-minute information (Art. 20(1)); assistance above 90 minutes on journeys over 3 hours, EUR 80 for 2 nights (Arts. 21, 23); complaint time limits (Art. 27); dates (Arts. 29, 31, 32, 34). Information, access conditions and enforcement bodies only in outline"),
    "32021R0782": ("partial", "Transport/RailPassengers", "rail passengers' rights recast: scope and exemptions with the Art. 2(8) limits and the 2028 and 2030 phase-outs, through-tickets and the 75 % vendor liability, advance payments, Art. 18 reimbursement and re-routing (60 minutes, self-re-routing after 100 minutes, 30 days), Art. 19 compensation (25 % and 50 %, price base, delay outside the Union, EUR 4 threshold, Art. 19(9) and (10) exclusions, one month), Art. 20 assistance with the three-night cap, persons with reduced mobility (notification 24 hours or 36 until 30 June 2026, presentation time, reasons within five working days, accompanying person, mobility equipment), complaint and enforcement body time limits, dates; not modelled: the Annex I (CIV) liability rules of Arts. 13 and 17, the qualitative information and quality duties, season-ticket arrangements"),
    "32016R0679": ("formalised", "GDPR/", "lawful bases, rights, breaches, DPIA, fines, transfers, one-stop-shop"),
    "32024R1689": ("formalised", "AIAct/", "prohibited and high-risk classification, timeline, GPAI models (Arts. 51 to 56)"),
    "32017R0745": ("formalised", "MDR/", "classification, conformity, transition, PMS, vigilance, UDI, PRRC, clinical investigations"),
    "32019L0771": ("formalised", "Consumer/Dir2019_771", "legal guarantee: conformity, liability period, burden of proof, remedies"),
    "32022L2523": ("formalised", "Tax/Pillar2/", "scope, ETR, top-up tax, IIR and UTPR, safe harbours, filing"),
    "32004R0883": ("formalised", "Social/SocialSecurity", "applicable legislation, posting, unemployment, telework, before and after 2026/2359"),
    "32022L2555": ("formalised", "Digital/NIS2", "scope, essential and important entities, incident reporting, fines"),
    "32022R1925": ("formalised", "Digital/DMA", "gatekeeper designation, presumptions, deadlines, fines"),
    "32024R2847": ("formalised", "Digital/CRA", "product classes, conformity assessment, reporting, support period, fines"),
    "32023R2854": ("formalised", "Digital/DataAct", "access, B2B compensation, unfair terms, exceptional need, switching"),
    "32004R0139": ("formalised", "Competition/Merger*, Turnover", "Community dimension, turnover, time limits, referrals"),
    "32014L0104": ("formalised", "Competition/Damages", "scope and cartel definition (Art. 2), full compensation with interest (Art. 3), disclosure black, grey and white lists and use of file evidence (Arts. 5 to 7, RegioJet, PACCAR), effect of decisions (Art. 9), limitation start, five years and suspension (Arts. 10, 18(1), Cogeco, Volvo, Heureka), joint and several liability with SME and immunity derogations and contribution (Art. 11), passing-on and indirect purchasers (Arts. 12 to 14), cartel harm presumption and estimation (Art. 17), consensual settlements (Arts. 18, 19), temporal application (Art. 22)"),
    "32003R0001": ("formalised", "Competition/Antitrust, Fines", "Arts. 1 to 3 (legal exception, burden of proof, national law), decisions Arts. 7 to 10, cooperation Art. 11, fines and periodic penalties Arts. 23 and 24 with the 2006 Fining Guidelines, Leniency and Settlement Notices, limitation Art. 25"),
    "31962R0017": ("formalised", "Competition/Reg17Transition", "repealed by Art. 43(1) of Reg 1/2003 from 1 May 2004 except Art. 8(3), which applies to pre-2004 exemption decisions until their expiry (none known to run in 2026): surviving Art. 8(3) (grounds, retroactivity, window), Art. 8(1), (2) duration and renewal, notification system Arts. 4(2), 5(1), 7(2), 25 with amended deadlines, Art. 6 effective date, Art. 15(5), (6) immunity and Art. 15(2) ceiling compared with Art. 23(2) of Reg 1/2003; transition Arts. 34 and 43(3) of Reg 1/2003, agreement status after expiry (legal exception)"),
    "31974R2988": ("formalised", "Competition/Reg2988_74", "limitation in proceedings: three or five years and start for continuing infringements (Art. 1), interruption on notification to one participant, for all, fresh start, absolute limit of twice the period (Art. 2), suspension before the Court (Art. 3), proved equal to Art. 25 of Reg 1/2003; enforcement: five years from the final decision (Art. 4), interruption with no absolute limit (Art. 5), suspension for time to pay and by the Court (Art. 6); infringements before entry into force (Art. 7), exclusion of Reg 1/2003 measures (Art. 7a), entry into force 1.1.1975 (Art. 8)"),
    "31986R0812": ("formalised", "Competition/Reg17Transition", "spent (transitional measures of the 1985 Act of Accession, ended by 31.12.1995, fisheries integration by 1.1.1996): dumping and margin Art. 2, lesser duty Art. 10(2), 90-day retroactivity Art. 10(3), time limits Art. 5, five-year and transitional lapse Art. 12, expiry notice, refunds Art. 13, theorem that no measure can be in force in 2026"),
    "32006R0561": ("formalised", "Social/DrivingTime", "driving times, breaks, daily and weekly rest"),
    "32006R1907": ("formalised", "Chemicals/", "REACH: registration and tonnage bands, phase-in deadlines, no data no market, SVHC criteria, Arts. 7 and 33 (C-106/14), authorisation, Annex XVII entries 51, 52, 63, 78, 82"),
    "32008R1272": ("formalised", "Chemicals/CLP", "CLP: mixture classification (ATE additivity, skin/eye and aquatic summation with M-factors, CMR and 2023/707 concentration limits), pictogram precedence Art. 26, signal words Art. 20, label format Table 1.3 as amended by 2024/2865 and 2025/2439 (and Omnibus VI agreed text), fold-out and digital labels, Art. 30 relabelling"),
    "32004L0038": ("formalised", "Citizenship/", "family members (Arts. 2, 3, 7(4)), residence Arts. 6 and 7, retention of worker status Art. 7(3), documents Arts. 8 to 11, divorce Art. 13, permanent residence and continuity Arts. 16, 17, 20, 21, equal treatment Art. 24, expulsion Arts. 27 to 32"),
    "31993L0109": ("formalised", "Citizenship/EPElections", "EP elections, as amended by 2013/1/EU (repealed by 2025/1788 from 30 Sept 2027): Art. 3 rights and nationality periods, Art. 4 single vote, Art. 5 residence equivalence, Arts. 6 and 7 deprivation and the five-working-day check, Art. 8, declarations Arts. 9 and 10, exchange Art. 13 (dual-national gap), Art. 14 derogation (20 % on 1 Jan 1993, 5 and 10 year caps); with Electoral Act Arts. 3, 7, 9 to 11"),
    "32025L1788": ("formalised", "Citizenship/EPElections", "recast of 93/109 (applies from 30 Sept 2027): same core as 93/109 plus new declaration elements, Art. 13(1) six-week exchange start, Art. 14 means of voting, Art. 16 derogation without the 1993 date, reports Arts. 16(3), 17, 18, objection period Art. 20(6)"),
    "32015L0637": ("formalised", "Citizenship/ConsularProtection", "unrepresented citizens Arts. 4 and 6 (honorary consuls, effectiveness, accessibility and dual nationals, recital 8), access and honorary consuls Arts. 2 and 7(1), redirection Arts. 3 and 7(3), family members Art. 5, identification Art. 8, assistance Art. 9, consultation Art. 10(2), Lead State Art. 13, undertaking and reimbursement Art. 14, crisis pro-rata and UCPM deduction Art. 15, dates Arts. 17, 18, 20; amending proposal COM(2023) 930 pending"),
    "32019L0997": ("partial", "Citizenship/ConsularProtection", "EU ETD: application date 9.12.2025 (Art. 19), consultation and issue time limits in working days (Art. 4), objection and extreme urgency (Art. 4(4), (6)), validity (Art. 6), data retention (Art. 15(4)); form, sticker and security features not modelled"),
    "32008L0094": ("formalised", "Social/Insolvency", "Insolvency Directive (codified, as amended by 2015/1794): scope and exclusions Arts. 1 and 2 (Tümer), state of insolvency and national extensions, guarantee of outstanding pay and severance Art. 3, limitations Art. 4 (three months, six-month and 18-month reference periods, most favourable eight weeks, ceilings), financing Art. 5, social security and pensions Arts. 6 to 8 (Robins, Hogan, Hampshire, C-168/18), competent institution and information Arts. 9 and 10 (Holmqvist), non-regression and abuse Arts. 11 and 12 (Walcher), final provisions Arts. 13 to 18"),
    "32003L0088": ("formalised", "Social/WorkingTime", "daily and weekly rest, breaks, 48-hour average, annual leave, night work (Arts. 3 to 8)"),
    "32002L0015": ("formalised", "Social/RoadTransportWorkingTime, RoadTransportWorkingTimeTests", "road transport working time: scope with self-employed drivers from 23.3.2009 and false self-employment (Arts. 2, 3(e)), working time, availability and waiting (Art. 3(a), (b)), 60-hour weekly maximum and 48-hour average over four months, six months by derogation (Arts. 4, 8), several employers (Art. 4(b)), six consecutive hours and 30/45-minute breaks in 15-minute parts (Art. 5), rests through Reg 561/2006 (Art. 6), ten hours with night work (Art. 7), records kept two years (Art. 9), stricter national rules (Art. 10), dates (Arts. 14, 15); not modelled: Art. 4(a) third sentence, Arts. 11 to 13"),
    "32006R1082": ("formalised", "Regional/EGTC", "EGTC as amended by 1302/2013: eligible members and composition incl. third countries and OCTs with the neighbourhood test (Arts. 3, 3a), registered office (Art. 1(5)), approval procedure with grounds, reasons, six-month limit, interruption and ten-working-day reply, tacit approval and formal approval by the office State (Art. 4(3)), third-country and OCT approval (Arts. 4(3a), 4a), amendments and accession (Art. 4(6), (6a)), legal personality and OJ notice (Art. 5), applicable law, control and jurisdiction (Arts. 2, 6, 15), tasks (Art. 7), convention and statutes content (Arts. 8, 9), organs and budget (Arts. 10, 11), liability, limited liability (Art. 12), public interest (Art. 13), dissolution (Art. 14), fees and dates (Arts. 16 to 18); transitional rules of 1302/2013 Art. 2"),
    "31991R1911": ("formalised", "Regional/CanaryIslands", "Canary Islands, as amended by 284/92, 2674/1999 and 1105/2001 (largely spent, not repealed): status of every article on 10.12.2026, Art. 4 VAT and excise exclusion with customs/VAT import classification, Art. 5 APIM band, increase limit, 20 % yearly reduction, Annex suspension, exemptions and deemed approval, Art. 6 CCT phasing, CAP suspension, deflection levy, tarifa especial, Arts. 9 to 11 dates; successor AIEM Decisions 2002/546, 377/2014 and 2020/1792 (ceilings, Annex I, eligibility, EUR 150 million cap, continuity to 31.12.2027)"),
    "32013R1370": ("formalised", "Agriculture/CMO/Intervention", "reference thresholds, intervention prices, quantitative limits"),
    "32011L0083": ("partial", "Consumer/Dir2011_83", "right of withdrawal only (Arts. 9 to 16)"),
    "32019L0770": ("partial", "Consumer/Dir2019_770", "liability of the trader and remedies (Arts. 8, 11, 12, 14)"),
    "31993L0013": ("formalised", "Consumer/UnfairTerms", "scope, unfairness test, core-term transparency, Annex, contra proferentem, Art. 6(1) consequences with CJEU case law, ex officio review, restitution, Art. 8b penalties"),
    "32014L0026": ("formalised", "Copyright/CollectiveManagement", "CRM Directive: CMO and IME scope Art. 2 and 3, rightholders' rights and withdrawal Art. 5, general assembly Art. 8, deductions and management fees Arts. 12, 14, 15, distribution and non-distributable amounts Art. 13, transparency report Art. 22, Title III multi-territorial licensing Arts. 24 and 27 to 32, ADR Art. 34(2)"),
    "32014L0060": ("formalised", "Culture/ReturnOfObjects", "return of cultural objects: scope Arts. 1, 2, 14, 15, Art. 5 six-month check and IMI, Art. 6 documents, Art. 8 time limits (3, 30, 75 years, bilateral), Art. 8(2), return order Art. 9, compensation and burden of proof Art. 10, costs Arts. 11 and 12, reports Art. 17"),
    "32006L0112": ("partial", "Tax/VAT/", "definitions, place of supply, OSS, rates, SME scheme"),
    "32011L0016": ("partial", "Tax/DAC/", "DAC6, DAC7 and DAC8 reporting only"),
    "32021R2115": ("partial", "Agriculture/CAP/", "direct payments and conditionality"),
    "32021R2116": ("partial", "Agriculture/CAP/Conditionality", "conditionality controls and penalties (Arts. 83 to 86)"),
    "32013R1308": ("partial", "Agriculture/CMO/", "intervention, Art. 78 and Annex VII, contracts, exceptional measures"),
    "32021R0817": ("formalised", "Programmes/Erasmus", "Erasmus+ 2021-2027: programme period and transition (Arts. 1, 35 to 37), envelope and additional allocation, indicative distribution with minima and pro rata split (Art. 17), cumulative financing and Seal of Excellence (Art. 32), associated and non-associated countries (Arts. 19 to 21), key actions and Jean Monnet (Arts. 3 to 14), young people and capacity presumption, evaluation and management deadlines (Arts. 15, 24, 26, 28, 33)"),
    "32013R1380": ("partial", "Fisheries/", "landing obligation and fishing opportunities (Arts. 15 to 17)"),
    "32009R1224": ("partial", "Fisheries/Control, Quotas", "logbook tolerance, point system, quota deductions"),
    "32009R0987": ("partial", "Social/SocialSecurity", "posting and unemployment implementing rules"),
    "32022R2065": ("partial", "Digital/DSA", "VLOP and VLOSE threshold, exemptions, fee, fines"),
    "32024R0900": ("formalised", "Digital/PoliticalAdvertising", "political advertising: definition and exclusions Arts. 1(2), 1(3), 3(2), political actors Art. 3(4), Art. 5 non-discrimination and three-month sponsor rule, declarations, record keeping and 7-year retention, labels and transparency notices Arts. 11 and 12, European repository Art. 13, Arts. 14 to 17 with deadlines, targeting Art. 18, legal representative, cross-border deadlines Art. 23, sanctions Art. 25, timeline"),
    "32022R2554": ("partial", "Digital/DORA", "major ICT incidents: classification and reporting"),
    "32025R2518": ("partial", "GDPR/OneStopShop", "procedural deadlines in cross-border cases"),
    "32011R0182": ("formalised", "Institutions/Comitology", "advisory, examination and appeal committee procedures, Arts. 7, 8, 11, time limits"),
    "32011L0092": ("partial", "Environment/EIA", "Environmental impact assessment: Annex I and II headings and Annex I thresholds, screening, exemptions, consultations, decision, monitoring, review, transitional dates, authority objectivity, confidentiality, penalties, reporting, final provisions and Annex VI correlations; omits the historical procedure and detailed national implementation"),
    "31992L0043": ("formalised", "Environment/Natura2000, Species", "Natura 2000 sites, Art. 6(3) and (4), Arts. 12, 14, 16 and 17, annex listings for eight species, wolf amendment 2025/1237"),
    "32009L0147": ("partial", "Environment/Birds", "SPA trigger (Art. 4), general protection and derogations (Arts. 5 and 9)"),
    "32013R0216": ("formalised", "Institutions/OfficialJournal", "electronic OJ, all 5 articles as amended by 2018/2056 and 2024/741: authentic edition (Arts. 1, 3 old and new, Art. 3(3) transition), Art. 2(1) three wordings, Art. 2(2) to (4) removal with notice, Art. 4, Art. 5; act-by-act citations, Art. 297 TFEU entry into force, Racke, Skoma-Lux"),
    "32001R1049": ("formalised", "Institutions/AccessToDocuments", "beneficiaries, exceptions (Art. 4, with Aarhus Art. 6(1) and case law), partial access, 30 years, time limits and silence (Arts. 7, 8), sensitive documents"),
    "31983R0354": ("formalised", "Institutions/HistoricalArchives", "historical archives as amended by 1700/2003 and 2015/496: institutions covered, 30-year rule, Art. 1(3) to (5), Art. 2 surviving exceptions (privacy with 2018/1725, commercial interests with prior information and public interest, sensitive documents), Art. 3 Euratom classification, Art. 5 reviews, Arts. 6 and 7, Art. 8 and Annex deposit at the EUI, Art. 8(10) contributions"),
    "32014R0806": ("formalised", "Banking/", "resolution conditions, FOLTF, tools, bail-in waterfall, NCWO, Fund 8 % / 5 %, MREL levels, SRF target; also as amended by 2026/808"),
    "32014L0059": ("partial", "Banking/Waterfall", "creditor hierarchy (Arts. 48, 108, also as amended by 2026/806)"),
    "32013R0575": ("partial", "Banking/Prudential", "own funds ratios Art. 92, output floor and phase-in Art. 465, leverage and G-SII leverage buffer, large exposures Arts. 392 and 395, LCR and NSFR thresholds, FRTB dates; risk weights not modelled"),
    "32013L0036": ("partial", "Banking/Buffers", "combined buffer requirement Arts. 128 to 140, buffer procedures, MDA and L-MDA Arts. 141 to 141b, P2R composition Art. 104a(4)"),
    "31987R2658": ("partial", "Customs/Nomenclature, GIR, Duty, CN2027", "code structure (Art. 3), annual CN (Art. 12), GIR 1 to 6, duty rules of Annex I Part One, CN 2027 excerpt"),
    "32013R0952": ("partial", "Customs/UCC", "BTI validity (Arts. 33, 34), customs value (Arts. 70 to 74), customs debt on release (Arts. 77, 85)"),
    "32009R1186": ("partial", "Customs/LowValue", "negligible-value relief (Arts. 23, 24), deleted by 2026/382 and replaced by the EUR 3 duty"),
    "32026R2108": ("partial", "Customs/LowValue, UCC", "Union handling fee (Art. 20) and application dates"),
    "32014R0269": ("formalised", "Sanctions/", "asset freeze Art. 2 with ownership and control (Art. 1(i), (j), aggregation and chains per Commission FAQ), listing criteria Art. 3, derogations and exemptions Arts. 2a, 4 to 7, reporting Arts. 8 and 9(2), circumvention Art. 9, liability Art. 10, review and duration to 22.9.2029, scope Art. 17"),
    "32014L0024": ("formalised", "Procurement/", "thresholds 2026-2027 (Art. 4, Del. Reg. 2025/2152), estimated value and lots (Art. 5), in-house and cooperation (Art. 12), time limits (Arts. 27 to 31, 47, 53), exclusion and self-cleaning (Art. 57), award and abnormally low tenders (Arts. 67, 69), modifications (Art. 72)"),
    "32002R0178": ("partial", "Food/GeneralFoodLaw", "definition of food and food business (Arts. 2, 3), precautionary principle (Art. 7), food safety and batch presumption (Art. 14), traceability (Art. 18), withdrawal and recall (Art. 19), RASFF (Art. 50); EFSA (Chapter III) not modelled"),
    "32011R1169": ("formalised", "Food/FoodInformation", "mandatory particulars and omissions (Arts. 9, 16), x-height (Art. 13), allergens (Art. 21, Annex II), QUID (Art. 22, Annex VIII), net quantity (Art. 23, Annex IX), date marking (Art. 24, Annex X), nutrition declaration and exemptions (Arts. 30 to 32, Annexes V, XIII, XIV)"),
    "32001L0083": ("partial", "Health/", "MA validity and renewal (Art. 24), sunset clause, generics and data and market protection (Art. 10(1)); repealed from 24 December 2028 by Dir 2026/2649"),
    "32004R0726": ("partial", "Health/", "centralised scope (Art. 3, Annex), CHMP and Commission time limits (Arts. 6, 9, 10), validity and sunset (Art. 14), data protection (Art. 14(11))"),
    "32000R0141": ("partial", "Health/Orphan", "orphan market exclusivity (Art. 8)"),
    "32006R1901": ("partial", "Health/Orphan, SPC", "paediatric rewards (Arts. 36, 37)"),
    "32009R0469": ("partial", "Health/SPC", "SPC duration (Art. 13) with C-125/10 and C-471/14"),
    "32026R2648": ("partial", "Health/", "new centralised scope (Art. 3, Annex I), time limits (Arts. 7, 13, 14), validity (Art. 18), vouchers (Arts. 41 to 44), orphan exclusivity (Arts. 73, 74), transitional rules (Arts. 186, 187)"),
    "32026L2649": ("partial", "Health/", "validity (Art. 49), data and market protection (Arts. 83 to 85), paediatric SPC extension (Art. 88), transition (Arts. 221, 222)"),
    "32003L0087": ("formalised", "Climate/Cap, Compliance, FreeAllocation, MSR, ETS2", "cap and linear reduction factor (Art. 9), surrender and excess emissions penalty (Arts. 12, 16, Billerud, Nordzucker), maritime phase-in (Arts. 3ga, 3gb), free allocation with CBAM factor and conditionality (Art. 10a), ETS2 postponement, cap and price measures (Arts. 30c, 30e, 30h, 30k, Reg 2026/667), with the MSR Decision 2015/1814 as amended by 2026/2402"),
    "32023R0956": ("formalised", "Climate/CBAM", "de minimis 50 t (Art. 2a, Reg 2025/2083), certificates after free allocation adjustment and foreign carbon price (Arts. 6, 9, 22, 31, Regs 2025/2620 and 2026/2498), quarterly holding, deadlines, penalties (Art. 26)"),
    # Commission acts (listed apart from the main list)
    "32023R2831": ("formalised", "Competition/StateAidDeMinimis", "de minimis ceiling, cumulation, register"),
    "32019L0633": ("formalised", "Competition/UnfairTradingPractices", "scope bands Art. 1(2) with Recommendation 2003/361 turnover aggregation, public-authority buyers, establishment, application in time Arts. 1(3), 1(4), 13 (with the textual gap), payment periods Art. 3(1)(a) with exemptions, short-notice cancellations Art. 3(1)(b), black and grey lists Art. 3(1), (2), estimates Art. 3(3), overriding mandatory Art. 3(4), complaints and standing Art. 5, powers and penalties Art. 6 with C-311/24, minimum harmonisation Art. 9, reporting and evaluation Arts. 10, 12"),
    "32026R0697": ("formalised", "Competition/UnfairTradingPractices", "cross-border and widespread practices Art. 3, information and notification deadlines Arts. 7, 11 under Reg. 1182/71, enforcement of fines Art. 9, costs Art. 10, refusal grounds Art. 13, voluntary cooperation Arts. 15 to 17, languages Arts. 14, 25, coordinated actions Arts. 18 to 24, third-country operators Arts. 26, 27, delegation and reporting dates Arts. 28, 31, application Art. 33"),
    "32015R1589": ("formalised", "Competition/StateAidProcedure", "notion of aid (Art. 107(1) criteria, MEO test), existing and new aid, notification and standstill, preliminary examination, Lorenz, formal investigation, decisions, recovery with interest, limitation"),
    "32004R0794": ("partial", "Competition/StateAidProcedure", "Art. 4(1) alterations, Art. 8 time limits, Arts. 9 and 11 recovery interest"),
    "32014R0651": ("partial", "Competition/StateAidProcedure", "Art. 3 exemption, a few Art. 4 notification thresholds, Art. 59 expiry"),
    "32023R2832": ("formalised", "Competition/StateAidDeMinimis", "SGEI de minimis ceiling"),
    "32024R1772": ("formalised", "Digital/DORA", "classification and materiality thresholds"),
    "32023R0914": ("partial", "Competition/MergerProcedure", "time periods and working days (Arts. 7, 8, 24)"),
    "32025R0301": ("partial", "Digital/DORA", "report time limits (Art. 5)"),
    "32024R2690": ("partial", "Digital/NIS2", "significant incidents (Arts. 3 to 14)"),
    "32022R1172": ("partial", "Agriculture/CAP/Conditionality", "conditionality penalties (Arts. 9 to 11)"),
    "32019R1715": ("partial", "Food/GeneralFoodLaw", "RASFF notification types and alert time limits (Arts. 2, 17 to 20)"),
    "32026R2152": ("formalised", "Customs/LowValue", "Union handling fee of EUR 2 per item from 1 November 2026"),
    "32000L0078": ("formalised", "Social/EqualTreatment", "scope, direct and indirect discrimination, harassment, Arts. 4(1), 4(2) (Egenberger), 5 (HK Danmark), 6(1) (Mangold, Age Concern), burden of proof, victimisation"),
    "32023L0970": ("partial", "Social/EqualTreatment", "pay gap indicators (Art. 9(1)), reporting schedule (Art. 9(2) to (5)), joint pay assessment (Art. 10), Arts. 5(2), 6(2), 7(4), 18(2), 21(1)"),
    "32010L0041": ("formalised", "Social/SelfEmployedEquality", "scope incl. assisting spouses and life partners (Art. 2), direct and indirect discrimination, harassment, instruction (Arts. 3, 4), positive action (Art. 5), company between spouses (Art. 6), social protection (Art. 7), maternity allowance of at least 14 weeks and its sufficiency benchmarks and services (Art. 8), defence of rights and uncapped compensation (Arts. 9, 10), non-regression (Art. 14), dates and the 2014 extension (Arts. 15 to 18), equality bodies moved to Directive 2024/1500; not modelled: Arts. 12, 13"),
    "32014L0050": ("formalised", "Social/PensionPortability", "scope and exclusions (Art. 2), definitions (Art. 3), three-year cap on waiting plus vesting periods and vesting age of 21 (Art. 4(1)(a), (b)), refund of contributions or investment value (Art. 4(1)(c)), collective agreements (Arts. 4(2), 5(4)), dormant rights and their fair treatment (Art. 5(1), (2)), small benefits paid as a capital sum (Art. 5(3)), information on request (Art. 6), more favourable rules (Art. 7(1)), dates (Arts. 8 to 10); not modelled: non-regression (Art. 7(2)), Art. 6(5)"),
    "32001L0023": ("formalised", "Social/TransferOfUndertakings", "Transfer of Undertakings Directive as amended by 2015/1794: scope (identity of the economic entity, public administrations, seagoing vessels), employees and Art. 2(2) exclusions, automatic transfer and optional joint liability, failure to notify, collective agreements with the one-year floor, supplementary pensions, dismissal and the ETO exception, termination for substantial change, insolvency and serious crisis (Art. 5(1) to (3)), representation, information and consultation with the Art. 7(3), (5) options and the Art. 7(6) fallback, dates; not Art. 5(4) misuse, Arts. 8, 9, 11"),
    "32008L0104": ("formalised", "Social/TemporaryAgencyWork", "Temporary Agency Work Directive: scope and the training-scheme option (Arts. 1, 3), restrictions justified on grounds of general interest (Art. 4), equal treatment in basic working and employment conditions and the user's protective rules (Art. 5(1)), derogations for permanent contracts, collective agreements and national arrangements with a qualifying period, successive assignments (Art. 5(2) to (5)), vacancies, void hiring clauses, no fees to workers, facilities (Art. 6(1) to (4)), representation thresholds (Art. 7), information of representatives (Art. 8), dates; not Art. 6(5), Art. 9(2), Art. 10"),
    "32019L1158": ("formalised", "Social/WorkLifeBalance", "paternity, parental and carers' leave, force majeure, pay with the Art. 20(2) and 20(7) rules, flexible working, Arts. 10 to 12 protections, dates (Arts. 2 to 12, 16, 18 to 21); not Arts. 13 to 15 and 17"),
    "32016R1036": ("formalised", "Trade/Dumping, Measures, Timeline", "normal value incl. Art. 2(6a) and 2(7), export price, fair comparison, W-W margin without zeroing (C-351/04), standing, negligible imports, de minimis, lesser duty and Art. 7(2a)-(2d), sampling Art. 9(6), time limits Arts. 5(9), 6(9), 7, 19a, expiry Art. 11(2), (5)"),
    "32021R0818": ("formalised", "Programmes/CreativeEurope", "Creative Europe 2021-2027: programme period and retroactive application (Arts. 1, 27), envelope EUR 1 842 m and EUR 600 m (2018 prices) with the indicative 33/58/9 floors and ceiling, instalment cap (Art. 8), association of third countries and AVMSD conditions with the 2026 participation table (Art. 9), eligible entities (Art. 17), public-revenue capacity presumption (Art. 13(5)), 2021 retroactive costs (Art. 16(3)), cumulative funding and Seal of Excellence (Art. 19), evaluation and delegation dates (Arts. 21, 22), transition (Art. 26); co-financing of the 2026 cooperation call and the ECoC Melina Mercouri Prize from the work programme"),
    "32019R0788": ("formalised", "Citizenship/CitizensInitiative", "right to support and minimum age (Art. 2), validity with all versions of Annex I incl. 2024/1082 (Art. 3), organisers (Art. 5), registration and partial registration (Art. 6), collection (Art. 8), reporting, verification, submission, hearing, meeting and communication (Arts. 9 to 15), funding disclosure (Art. 17), destruction of data (Art. 19); transitional Reg 211/2011 (Art. 27)"),
    "32021R0692": ("formalised", "Programmes/CERV", "CERV 2021-2027: strands, envelope EUR 641 705 000 and EUR 800 m (2018 prices) top-up with their splits (Art. 7(1) to (4)), minimum shares and ten-point tolerance (Art. 7(5) to (8)), retroactive cost eligibility, association of third countries (Art. 8), cumulative funding and Seal of Excellence (Art. 13), eligible entities and Equinet (Art. 14), evaluation and delegation dates (Arts. 17, 18), repeal and transition (Arts. 23 to 25); co-financing rate as a work programme parameter"),
    "32016R1037": ("partial", "Trade/AntiSubsidy", "benefit and per-unit amount (Arts. 6(b), 7), de minimis and negligible volumes (Art. 14), duty capped at the subsidy with Union-interest lesser duty (Arts. 12(1), 15(1))"),
    "31976R1506": ("formalised", "Regional/HistoricMeasures", "spent Friuli earthquake contribution: 30 % below 10 million units of account, 10 % to 30 % above (non-monotone at the threshold), four-point interest subsidy (Art. 2), application deadline 31.12.1976 and expedited procedure (Art. 4(2), (3)), entry into force; theorems that it is spent"),
    "31984R0215": ("formalised", "Regional/HistoricMeasures", "spent Greek islands specific measure: islands covered and exclusions (Art. 2), programme period 1.4.1984 to 31.3.1989 (Art. 3(6)), rates of Reg 2615/80 Art. 5 as amended by 214/84 and the Art. 5(2) transport, environment and desalination rates, degressive aids, no aggregation (Art. 5(3)), retroactive eligibility and advances (Art. 6); theorems that it is spent and outlived its legal basis"),
    "31984R0219": ("formalised", "Regional/HistoricMeasures", "spent textile-zones specific measure as amended by 3636/85: Member States of the zones (Art. 2(2)), programme periods incl. the German one to 25.2.1991, Art. 5(1) rates, degressive 70/55 and 60/50 aids, ECU 120 000 feasibility cap, 10 % investment supplement, no aggregation and 20 % own share (Art. 5(2), (3)), eligibility and advances (Art. 6); theorems that it is spent"),
}

# Acts that CELLAR flags in force although most of their provisions are repealed: shown with a
# note in the top list (checked by hand against the repealing acts).
NOTES = {
    "31962R0017": "repealed by Reg 1/2003 (Art. 43) except Art. 8(3)",
    "31971R1408": "replaced by Reg 883/2004; still applies in a few residual cases",
    "32013R1306": "repealed by Reg 2021/2116 from 2023, some articles still apply",
}

STATUSES = ["formalised", "partial", "todo"]
LABEL = {"formalised": "formalised", "partial": "partial (a few articles)", "todo": "to do"}


def shown_status(a):
    """Status shown per act: complete (every article covered), core provisions (MODELLED
    "formalised"), partial, to do."""
    if a["status"] == "todo":
        return "to do"
    if a.get("art") and a["art"]["complete"]:
        return "complete"
    return "core provisions" if a["status"] == "formalised" else "partial"


def art_cell(a):
    s = a.get("art")
    if not s:
        return ""
    return f"{s['covered']}/{s['total']}" + (f", {s['partly']} partly" if s["partly"] else "")


def art_stats(xs):
    """Article figures of the modelled acts among xs."""
    mod = [a for a in xs if a["status"] != "todo"]
    lst = [a for a in mod if a.get("art")]
    return {"modelled": len(mod), "listed": len(lst),
            "complete": sum(1 for a in lst if a["art"]["complete"]),
            "covered": sum(a["art"]["covered"] for a in lst),
            "partly": sum(a["art"]["partly"] for a in lst),
            "total": sum(a["art"]["total"] for a in lst)}

stats = {"requests": 0}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- SPARQL with cache

def http_get(url, headers, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                raise
            log(f"  retry after error: {e}")
            time.sleep(5 * (i + 1))


def sparql(name, query):
    key = hashlib.sha1(query.encode()).hexdigest()[:12]
    path = os.path.join(DATA, "sparql", f"{name}-{key}.json.gz")
    if os.path.exists(path) and not REFRESH:
        with gzip.open(path, "rb") as f:
            body = f.read()
    else:
        if stats["requests"]:
            time.sleep(PAUSE)
        stats["requests"] += 1
        log(f"  query {name}")
        url = ENDPOINT + "?" + urllib.parse.urlencode({"query": PREFIX + query})
        body = http_get(url, {"Accept": "application/sparql-results+json"})
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with gzip.open(path, "wb") as f:
            f.write(body)
    rows = json.loads(body)["results"]["bindings"]
    return [{k: v["value"] for k, v in r.items()} for r in rows]


SCOPE = f"""?w cdm:resource_legal_in-force {TRUE} ;
     cdm:resource_legal_id_sector "3"^^{STR} ;
     cdm:resource_legal_repertoire "REP"^^{STR} ;
     cdm:resource_legal_id_celex ?c ."""


def by_decade(name, select, body, group=""):
    rows = []
    for dec in DECADES:
        q = (f"SELECT DISTINCT {select} WHERE {{ {SCOPE}\n"
             f"  FILTER(REGEX(STR(?c), \"^{dec}[0-9][RL]\"))\n  {body} }} {group}")
        rows += sparql(f"{name}-{dec}", q)
    return rows


def load():
    acts = {}
    for r in by_decade("acts", "?c ?rt ?eov", """
  OPTIONAL { ?w cdm:work_has_resource-type ?rt }
  OPTIONAL { ?w cdm:resource_legal_date_end-of-validity ?eov }"""):
        a = acts.setdefault(r["c"], {"celex": r["c"], "rt": set(), "eov": set(), "agents": set(),
                                     "codes": set(), "title": "", "cit3": 0, "cit6": 0})
        if "rt" in r:
            a["rt"].add(r["rt"].rsplit("/", 1)[1])
        if "eov" in r:
            a["eov"].add(r["eov"][:10])
    total = int(sparql("count", f"SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE {{ {SCOPE}\n"
                                f"  FILTER(REGEX(STR(?c), \"^3[0-9]{{4}}[RL]\")) }}")[0]["n"])
    if total != len(acts):
        raise RuntimeError(f"{len(acts)} acts by decade, {total} in all")
    for r in by_decade("agents", "?c ?ag", "?w cdm:work_created_by_agent ?ag ."):
        acts[r["c"]]["agents"].add(r["ag"].replace(CB, ""))
    for r in by_decade("codes", "?c ?code", "?w cdm:resource_legal_is_about_concept_directory-code ?code ."):
        acts[r["c"]]["codes"].add(r["code"].replace(DIR, ""))
    for r in by_decade("titles", "?c ?title", """
  ?e cdm:expression_belongs_to_work ?w ;
     cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> ;
     cdm:expression_title ?title ."""):
        a = acts[r["c"]]
        if not a["title"] or len(r["title"]) < len(a["title"]):
            a["title"] = r["title"]
    for r in by_decade("citations", "?c ?sec (COUNT(DISTINCT ?s) AS ?n)", """
  ?s cdm:work_cites_work ?w . ?s cdm:resource_legal_id_sector ?sec .
  FILTER(STR(?sec) IN ("3", "6"))""", "GROUP BY ?c ?sec"):
        acts[r["c"]]["cit" + r["sec"]] = int(r["n"])

    labels = {}
    for r in sparql("labels", f"""SELECT DISTINCT ?k ?l WHERE {{
  ?k <http://www.w3.org/2004/02/skos/core#inScheme> <{DIR[:-1]}> ;
     <http://www.w3.org/2004/02/skos/core#prefLabel> ?l . FILTER(LANG(?l) = "en") }}"""):
        labels[r["k"].replace(DIR, "")] = r["l"]

    repertoire = {}
    for r in sparql("repertoire", f"""SELECT ?r (COUNT(DISTINCT ?w) AS ?n) WHERE {{
  ?w cdm:resource_legal_in-force {TRUE} ; cdm:resource_legal_id_sector "3"^^{STR} ;
     cdm:resource_legal_type ?t . FILTER(STR(?t) IN ("R", "L"))
  OPTIONAL {{ ?w cdm:resource_legal_repertoire ?r }} }} GROUP BY ?r"""):
        repertoire[r.get("r", "(none)")] = int(r["n"])
    return acts, labels, repertoire


# ---------------------------------------------------------------- repository

def crossref_domains():
    """Source acts of the cross-reference domains: parsed from tools/crossref/fetch.py."""
    path = os.path.join(ROOT, "tools", "crossref", "fetch.py")
    tree = ast.parse(open(path).read())
    lists, domains = {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if isinstance(node.value, ast.List):
                try:
                    lists[name] = ast.literal_eval(node.value)
                except ValueError:
                    pass
            if name == "DOMAINS" and isinstance(node.value, ast.Dict):
                for k, v in zip(node.value.keys, node.value.values):
                    seeds = v.elts[2]
                    if isinstance(seeds, ast.Name):
                        domains[k.value] = lists.get(seeds.id, [])
                    else:
                        domains[k.value] = ast.literal_eval(seeds)
    out = {}
    for d, seeds in domains.items():
        for c in seeds:
            out.setdefault(c, []).append(d)
    return out


def overrides():
    path = os.path.join(ROOT, "tools", "crossref", "overrides.json")
    with open(path) as f:
        return {o["celex"]: o for o in json.load(f)["acts"]}


def claims():
    """Chapters ("07") and acts (CELEX) claimed by contributors, from tools/coverage/claims.json."""
    path = os.path.join(ROOT, "tools", "coverage", "claims.json")
    with open(path) as f:
        return {c["target"]: c for c in json.load(f)["claims"]}


CLAIMS = claims()


def claim_note(key):
    c = CLAIMS.get(key)
    if not c:
        return ""
    return f"claimed by {c['by']}" + (f" ([issue]({c['issue']}))" if c.get("issue") else "")


ACT_RE = re.compile(r"\b(Regulation|Directive)s?\b[^/\n]{0,30}?(No\.? )?(\d{1,4})/(\d{2,4})\b")


def to_celex(kind, no, a, b):
    if kind == "Directive" or not no:
        year, num = a, b
        if kind == "Regulation" and len(a) != 4:  # "1182/71" without "No"
            year, num = b, a
    else:
        num, year = a, b
    if len(year) == 2:
        year = ("19" if int(year) > 30 else "20") + year
    if len(year) != 4:
        return None
    return f"3{year}{'L' if kind == 'Directive' else 'R'}{int(num):04d}"


def heading_acts():
    """Acts named in the headings ('# ' lines) of module docstrings under EuLawLean/."""
    found = {}
    for d, _, files in os.walk(os.path.join(ROOT, "EuLawLean")):
        if "CrossRef" in d:
            continue
        for fn in files:
            if not fn.endswith(".lean"):
                continue
            path = os.path.join(d, fn)
            for line in open(path, encoding="utf-8"):
                if line.startswith("# "):
                    for m in ACT_RE.finditer(line):
                        c = to_celex(m.group(1), m.group(2), m.group(3), m.group(4))
                        if c:
                            found.setdefault(c, set()).add(os.path.relpath(path, ROOT))
    return found


# ---------------------------------------------------------------- classification

def fill_agents(a):
    """Authors missing in CELLAR: read them from the title, when it says."""
    t = a["title"]
    if a["agents"] & {"EP", "CONSIL", "COM", "ECB"} or not t:
        return
    a["agents_from_title"] = True
    if "of the European Parliament and of the Council" in t:
        a["agents"] |= {"EP", "CONSIL"}
    elif re.match(r"^(Council|EEC Council)\b", t) or "of the Council of" in t:
        a["agents"].add("CONSIL")
    elif re.match(r"^Commission\b", t):
        a["agents"].add("COM")
    elif "of the European Parliament of" in t:
        a["agents"].add("EP")


def group_of(a):
    ag = a["agents"]
    if "CONSIL" in ag or "EP" in ag:
        return "main"
    if "COM" in ag:
        return "commission"
    if "ECB" in ag:
        return "ecb"
    return "other"


def adopter(a):
    ag = a["agents"]
    if "EP" in ag and "CONSIL" in ag:
        return "EP+C"
    if "CONSIL" in ag:
        return "C"
    if "EP" in ag:
        return "EP"
    if "COM" in ag:
        return {"REG_IMPL": "COM impl", "REG_DEL": "COM del", "DIR_IMPL": "COM impl",
                "DIR_DEL": "COM del"}.get(next(iter(sorted(a["rt"])), ""), "COM")
    return ",".join(sorted(ag)) or "?"


AMEND_RE = re.compile(r"^(amending|correcting|repealing)\b", re.I)


def subject(title):
    """The part of the title after 'of <date>', without the EEA mention."""
    t = re.sub(r"\s*\(?\s*Text with (EEA )?relevance[^)]*\)?\s*", " ", title).strip()
    t = re.sub(r"\s*\(\s*Codified version\s*\)", " (codified)", t, flags=re.I)
    m = re.search(r"\bof\s+\d{1,2}\s+\w+\s+\d{4},?\s+(.*)$", t)
    return (m.group(1) if m else t).strip()


def short_title(title):
    s = subject(title).replace("\u2014", "-").replace("\u2013", "-")
    m = re.search(r"\(([^()]*(Regulation|Directive|Act|Code)[^()]*)\)\s*$", s)
    if m and len(m.group(1)) < 70:
        return m.group(1)
    s = s.rstrip(" .")
    return s if len(s) <= 110 else s[:107].rsplit(" ", 1)[0] + "..."


def act_number(c):
    year, typ, num = c[1:5], c[5], c[6:].lstrip("0")
    m = re.match(r"(\d+)", num)
    n = m.group(1) if m else num
    kind = "Dir" if typ == "L" else "Reg"
    yy = year[2:] if int(year) < 1999 else year
    if typ == "R" and int(year) < 2015:
        return f"{kind} {n}/{yy}"
    return f"{kind} {yy}/{n}"


def primary_code(codes):
    return min(codes) if codes else ""


def chapter_of(a):
    p = primary_code(a["codes"])
    return p[:2] if p else "00"


def subchapter_of(a):
    p = primary_code(a["codes"])
    return p[:4] if len(p) >= 4 else ""


def eurlex(c):
    return f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{c}"


# ---------------------------------------------------------------- output

def pct(n, d):
    return f"{100 * n / d:.1f} %" if d else "-"


def status_counts(xs):
    return {s: sum(1 for a in xs if a["status"] == s) for s in STATUSES}


def row_counts(name, xs, link=None, extra=()):
    c = status_counts(xs)
    n = len(xs)
    done = c["formalised"] + c["partial"]
    cells = [f"[{name}]({link})" if link else name, str(n)]
    cells += [str(c[s]) for s in STATUSES]
    cells.append(pct(done, n))
    cells += list(extra)
    return "| " + " | ".join(cells) + " |"


def act_row(a, cols=("celex", "act", "by", "title", "cit", "articles", "status")):
    cells = []
    for col in cols:
        if col == "celex":
            cells.append(f"[{a['celex']}]({eurlex(a['celex'])})")
        elif col == "act":
            cells.append(act_number(a["celex"]))
        elif col == "by":
            cells.append(a["by"])
        elif col == "title":
            cells.append(a["short"].replace("|", "/"))
        elif col == "cit":
            cells.append(f"{a['cit3']}/{a['cit6']}")
        elif col == "articles":
            cells.append(art_cell(a))
        elif col == "status":
            s = shown_status(a)
            if a["status"] in ("formalised", "partial"):
                s += f": {MODELLED[a['celex']][2]}"
            if a["xref"]:
                s += f"; cross-references checked ({', '.join(a['xref'])})"
            if a["status"] == "todo" and a["celex"] in CLAIMS:
                s += f"; {claim_note(a['celex'])}"
            cells.append(s)
        elif col == "sub":
            cells.append(a["subname"])
        elif col == "chapters":
            cells.append(", ".join(sorted({c[:2] for c in a["codes"]})))
    return "| " + " | ".join(cells) + " |"


def slug(ch, labels):
    name = labels.get(ch, "Unclassified").lower()
    name = re.sub(r"[^a-z0-9]+", "-", name).strip("-")
    return f"{ch}-{name}"


def write(acts, labels, repertoire, excluded, warnings):
    main = [a for a in acts if a["group"] == "main"]
    com = [a for a in acts if a["group"] == "commission"]
    ecb = [a for a in acts if a["group"] == "ecb"]
    other = [a for a in acts if a["group"] == "other"]
    chapters = sorted({a["chapter"] for a in acts})
    n = len(main)
    c = status_counts(main)
    out = []
    w = out.append
    w("# Coverage of EU legislation in force")
    w("")
    w(f"Generated by `python3 -I tools/coverage/coverage.py` on {DATE} from CELLAR metadata "
      "(Publications Office of the EU) and the modules under `EuLawLean/`. Do not edit by hand.")
    w("")
    w("## Summary")
    w("")
    w(f"**{n} basic regulations and directives of the Parliament and Council or of the Council are in force** "
      f"({sum(1 for a in main if a['celex'][5] == 'R')} regulations, {sum(1 for a in main if a['celex'][5] == 'L')} directives; "
      f"{sum(1 for a in main if a['by'] == 'EP+C')} adopted by the Parliament and the Council, "
      f"{sum(1 for a in main if a['by'] == 'C')} by the Council alone). "
      f"Besides these, {len(com)} basic Commission acts are in force "
      f"({sum(1 for a in com if a['by'] == 'COM impl')} implementing, {sum(1 for a in com if a['by'] == 'COM del')} delegated, "
      f"{sum(1 for a in com if a['by'] == 'COM')} other, mostly pre-Lisbon) and {len(ecb)} ECB regulations; "
      "they are counted separately below.")
    w("")
    st = art_stats(main)
    ncomplete = sum(1 for a in main if shown_status(a) == "complete")
    w("| Status | Acts | Share |")
    w("|---|---:|---:|")
    for s in STATUSES:
        w(f"| {LABEL[s]} | {c[s]} | {pct(c[s], n)} |")
        if s == "formalised":
            nf = sum(1 for a in main if shown_status(a) == "core provisions")
            w(f"| of which complete (every article covered) | {c[s] - nf} | {pct(c[s] - nf, n)} |")
            w(f"| of which core provisions | {nf} | {pct(nf, n)} |")
    w(f"| **total** | **{n}** | 100 % |")
    w("")
    w(f"**Articles: {st['covered']:,} of the {st['total']:,} articles in force of modelled acts are covered "
      f"({pct(st['covered'], st['total'])})**, and {st['partly']:,} more are partly covered. The "
      "denominator counts only the articles of modelled acts that have an article list "
      f"({st['listed']} of the {st['modelled']} modelled acts of the main list), not the articles of "
      f"all acts in force. {ncomplete} acts are complete (every article covered).")
    w("")
    xr = [a for a in main if a["xref"]]
    w(f"Only formalisation in Lean counts as coverage above. Separately, the cross-reference checker "
      f"(`tools/crossref/`) has checked the references made by {len(xr)} of these acts "
      f"({pct(len(xr), n)}), {sum(1 for a in xr if a['status'] == 'todo')} of which are not formalised; "
      "checking an act's references says nothing about its rules, so those acts stay \"to do\".")
    w("")
    cm = status_counts(com)
    w(f"Commission acts: {cm['formalised']} formalised, {cm['partial']} partial, "
      f"{cm['todo']} to do (of {len(com)}).")
    w("")
    w("### By chapter of the Directory of EU legislation in force")
    w("")
    w("Primary chapter of each act (see Methodology). Columns: all acts, then formalised, partial, "
      "to do, and the share formalised in Lean (formalised or partial). The last two columns give "
      "the acts whose cross-references were checked (not counted as coverage) and the Commission "
      "acts of the chapter.")
    w("")
    w("| Chapter | Acts | Formalised | Partial | To do | Formalised in Lean | Cross-refs checked | Commission acts |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|")
    for ch in chapters:
        xs = [a for a in main if a["chapter"] == ch]
        ncom = sum(1 for a in com if a["chapter"] == ch)
        name = f"{ch} {labels.get(ch, 'Unclassified (no directory code)')}"
        if xs and all(a["status"] != "todo" for a in xs):
            name += " (complete)"
        elif ch in CLAIMS:
            name += f" ({claim_note(ch)})"
        w(row_counts(name, xs, f"coverage/{slug(ch, labels)}.md", [str(sum(1 for a in xs if a["xref"])), str(ncom)]))
    w(row_counts("**All chapters**", main, None, [str(sum(1 for a in main if a["xref"])), str(len(com))]))
    w("")
    full = complete_chapters(main, labels)
    if full:
        w("Chapters with every act formalised in Lean (formalised or partial): " + "; ".join(full) + ".")
        w("")
    w("Chapters and acts marked \"claimed\" are reserved by a contributor (`tools/coverage/claims.json`); "
      "see [CONTRIBUTING.md](CONTRIBUTING.md) to claim one.")
    w("")
    multi = sum(1 for a in main if len({x[:2] for x in a["codes"]}) > 1)
    w(f"{multi} of the {n} acts carry directory codes in more than one chapter; each is counted "
      "once, under its primary chapter, and its other chapters are listed in the chapter files.")
    w("")

    # articles by chapter
    w("### Articles of modelled acts, by chapter")
    w("")
    w("Main list only. Denominator: the articles in force of the modelled acts that have an "
      "article list (column \"With article list\"), not all articles of the chapter. Partly "
      "covered articles are not counted as covered.")
    w("")
    w("| Chapter | Modelled acts | With article list | Complete | Articles covered | Partly | Articles in listed acts | Share covered |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|")
    def art_row(name, x):
        return (f"| {name} | {x['modelled']} | {x['listed']} | {x['complete']} | {x['covered']:,} | "
                f"{x['partly']:,} | {x['total']:,} | {pct(x['covered'], x['total'])} |")
    for ch in chapters:
        x = art_stats([a for a in main if a["chapter"] == ch])
        if x["modelled"]:
            w(art_row(f"{ch} {labels.get(ch, 'Unclassified (no directory code)')}", x))
    w(art_row("**All chapters**", st))
    w("")
    sc = art_stats(com)
    if sc["listed"]:
        w(f"Commission acts (not included above): {sc['covered']:,} of {sc['total']:,} articles covered "
          f"({pct(sc['covered'], sc['total'])}) in the {sc['listed']} of {sc['modelled']} modelled "
          f"Commission acts that have an article list; {sc['complete']} complete.")
        w("")

    # top 30
    todo = sorted([a for a in main if a["status"] == "todo"], key=lambda a: (-(a["cit3"] + a["cit6"]), a["celex"]))
    w("## Top 30 suggested next acts")
    w("")
    w("Acts still to do, ranked by incoming citations recorded in CELLAR (`cdm:work_cites_work`): "
      "distinct citing acts of legislation (sector 3, in force or not) plus distinct citing documents "
      "of case law (sector 6). Citations measure practical weight only roughly: framework acts "
      "that many implementing acts cite rank high, and old acts have had more time to be cited.")
    w("")
    w("| # | CELEX | Act | By | Short title | Chapter | Cited by acts | Cited in case law | Total |")
    w("|---:|---|---|---|---|---|---:|---:|---:|")
    for i, a in enumerate(todo[:30], 1):
        w(f"| {i} | [{a['celex']}]({eurlex(a['celex'])}) | {act_number(a['celex'])} | {a['by']} | "
          f"{a['short'].replace('|', '/')}{' (' + NOTES[a['celex']] + ')' if a['celex'] in NOTES else ''} | {a['chapter']} | {a['cit3']} | {a['cit6']} | {a['cit3'] + a['cit6']} |")
    w("")

    # modelled
    w("## Modelled acts")
    w("")
    w("| CELEX | Act | By | Short title | Status | Articles | Modules | Scope modelled |")
    w("|---|---|---|---|---|---|---|---|")
    for a in sorted([a for a in acts if a["status"] in ("formalised", "partial")],
                    key=lambda a: (a["group"] != "main", STATUSES.index(a["status"]), a["celex"])):
        st, mods, scope = MODELLED[a["celex"]]
        w(f"| [{a['celex']}]({eurlex(a['celex'])}) | {act_number(a['celex'])} | {a['by']} | "
          f"{a['short'].replace('|', '/')} | {shown_status(a)} | {art_cell(a)} | `{mods}` | {scope} |")
    missing = sorted(set(MODELLED) - {a["celex"] for a in acts})
    if missing:
        w("")
        w("Modelled acts outside the scope (not basic, not in force, or not in CELLAR's directory): "
          + ", ".join(f"{c} ({excluded.get(c, 'not returned by CELLAR')})" for c in missing) + ".")
    w("")
    w("Cross-references checked but rules not formalised, counted as to do (source acts of "
      "`tools/crossref/fetch.py` DOMAINS): "
      + ", ".join(f"{act_number(a['celex'])} ({a['short']})" for a in sorted(acts, key=lambda a: a["celex"])
                  if a["xref"] and a["status"] == "todo") + ".")
    w("")

    # methodology (the extras fragment goes before it, see the end of write)
    methodology_at = len(out)
    w("## Methodology")
    w("")
    w("* **Source.** CELLAR SPARQL endpoint of the Publications Office, queried on "
      f"{DATE} (cached under `tools/coverage/data/sparql`).")
    w("* **In force.** `cdm:resource_legal_in-force` = true, CELEX sector 3, type R (regulations) or "
      "L (directives). Acts whose end of validity (`cdm:resource_legal_date_end-of-validity`) is "
      f"before {TODAY} and acts that the reviewed overrides of `tools/crossref/overrides.json` take out "
      f"of force are excluded ({len(excluded)} acts, listed at the end).")
    rep = ", ".join(f"{k} {v}" for k, v in sorted(repertoire.items(), key=lambda kv: -kv[1]))
    w("* **Basic act.** `cdm:resource_legal_repertoire` = `REP`, the Publications Office's own "
      "classification of the Directory of EU legislation in force: REP marks basic acts, LIE acts "
      "linked to a basic act (amending acts), CADUC lapsed acts. Of all R and L acts flagged in "
      f"force: {rep}. As a second filter, REP acts whose title subject starts with \"amending\", "
      "\"correcting\" or \"repealing\" are treated as pure amending acts and excluded "
      f"({sum(1 for v in excluded.values() if v.startswith('title'))} acts). Acts that amend "
      "others and also lay down rules of their own (\"... and amending ...\") stay in.")
    w("* **Main list.** Acts created by the Council (`cdm:work_created_by_agent` CONSIL), alone or "
      "with the European Parliament: the legislative acts and the Council's own regulations and "
      "directives (including its few implementing regulations, e.g. VAT Implementing Regulation "
      "282/2011 and sanctions lists). Commission acts (implementing, delegated and the older "
      "Commission regulations and directives) are counted apart: they are mostly technical "
      "measures (product authorisations, register entries, tariff classifications, trade "
      "defence) that depend on a basic act, and the CELLAR metadata gives no clean way to pick the "
      "important ones. They appear in the per-chapter counts, in the TSV and, when modelled, in "
      "the table above. ECB regulations are also counted apart.")
    w(f"* **Authors.** `cdm:work_created_by_agent`; when CELLAR gives no EP, Council, Commission or "
      f"ECB author, the title decides (\"of the European Parliament and of the Council\", \"Council "
      f"Regulation\", ...): {sum(1 for a in acts if a.get('agents_from_title'))} acts. Acts by the "
      "Parliament alone (Ombudsman statute) are in the main list.")
    w("* **Domains.** `cdm:resource_legal_is_about_concept_directory-code` (authority table "
      "`dir-eu-legal-act`); chapter = first two digits, subchapter = first four. CELLAR does not "
      "keep the order of the codes, so the primary code is the smallest one; acts in several "
      "chapters are listed under the primary one, with their other chapters noted.")
    w("* **Status.** `formalised` and `partial` come from the hand-reviewed table `MODELLED` in "
      "`tools/coverage/coverage.py`. Rule: *formalised* when the modules cover "
      "the mechanism the act exists for, across its main operative chapters; *partial (a few "
      "articles)* when they cover one chapter, one procedure or a handful of articles of a larger "
      "act. Acts only mentioned in docstrings do not count, and amending acts are covered through "
      "the act they amend. Each act is shown with one of three statuses: *complete* when every "
      "article in force is covered (see Articles below), otherwise *core provisions* for a "
      "formalised act and *partial* for a partial one (and *to do* for the rest). The counts of "
      "formalised and partial acts do not depend on the article lists; complete acts are counted "
      "among the formalised ones. Acts that are source acts of a domain in `tools/crossref/fetch.py` "
      "(parsed, read-only) are flagged \"cross-references checked\" but this is not coverage: "
      "they count as to do unless modelled. The script also scans "
      "the headings of module docstrings and warns about acts named there but missing from "
      "`MODELLED`.")
    w("* **Articles.** For each modelled act, the denominator is the list of articles of the "
      "latest consolidated version in force on CELLAR (or of the original text when the act was "
      "never consolidated), annexes and deleted articles excluded, cached under "
      "`tools/coverage/data/articles/` by `tools/coverage/articles.py`. The numerator is the "
      "hand-reviewed list in `tools/coverage/articles/*.json` "
      "(conventions in `tools/coverage/articles/README.md`): an article is *covered* when its "
      "operative content (rules, conditions, thresholds, time limits, exceptions, and for final "
      "provisions their dates and effects) is modelled, and *partly* covered when only some "
      "paragraphs or points are; partly covered articles do not count as covered, and articles "
      "cited for context only count as neither. CI (`tools/coverage/check_articles.py`) checks "
      "that every covered or partly covered article is in the act's article list and is cited "
      "(\"Art. N\", \"Arts. N to M\", ...) in one of the act's Lean modules. Acts without an "
      "article list show a blank Articles column and are left out of the article figures.")
    w("* **Citations.** Distinct works whose `cdm:work_cites_work` points to the act, by sector of "
      "the citing work (3 legislation, 6 case law). Shown as acts/case law in the chapter files.")
    w("")
    w("### Caveats")
    w("")
    w("* CELLAR metadata has errors: in-force flags lag behind repeals with deferred effect (see "
      "`tools/crossref/overrides.json`), some acts lack directory codes or authors, and the REP/LIE "
      "flag is sometimes wrong (a few REP acts are pure amending acts, caught by the title filter "
      "only when the title says so). The counts are therefore approximate, to a few per cent.")
    w("* \"In force\" in CELLAR means not repealed and not expired. It includes acts that are in "
      "force but not yet applicable, acts whose effects are spent (e.g. one-off financial "
      "measures), and old acts never formally repealed.")
    w("* Directives are counted as EU acts, not national transpositions.")
    w("* Decisions (CELEX type D), Treaty provisions and soft law are out of scope, though the "
      "repository models some (Council voting under Art. 16(4) TEU, adequacy decisions, the de "
      "minimis Notice).")
    w(f"* Groups outside the main list: {len(other)} acts with no Council, Commission or ECB author in CELLAR.")
    w("* Reference figures: the EUR-Lex statistics pages (https://eur-lex.europa.eu/statistics/) "
      "count acts adopted, repealed and expired per year, split into basic and amending acts, but "
      "give no total in force. Consistency checks made instead: the counts by type and author "
      "match direct COUNT queries on CELLAR; repealed acts (Directive 95/46, 85/374, 2008/48, "
      "2007/64, Regulation 1371/2007) are out and their successors in; the main list gains "
      "26 to 90 acts per adoption year since 2018, in line with the 50 to 80 basic legislative "
      "acts the EU adopts in a typical year.")
    if warnings:
        w("")
        w("### Warnings from the docstring scan")
        w("")
        for x in warnings:
            w(f"* {x}")
    w("")
    w("### Excluded acts")
    w("")
    w(", ".join(f"{c} ({why})" for c, why in sorted(excluded.items())) + ".")
    w("")

    # chapter files
    d = os.path.join(ROOT, "coverage")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):
        if old.endswith(".md"):
            os.remove(os.path.join(d, old))
    for ch in chapters:
        xs = sorted([a for a in main if a["chapter"] == ch], key=lambda a: (a["subchapter"], a["celex"]))
        cs = [a for a in com if a["chapter"] == ch]
        title = labels.get(ch, "Unclassified (no directory code)")
        o = [f"# {ch} {title}", "", f"[Back to COVERAGE.md](../COVERAGE.md). Generated on {DATE}; do not edit by hand.", ""]
        k = status_counts(xs)
        x = art_stats(xs)
        o.append(f"{len(xs)} basic acts of the Parliament and Council or of the Council: "
                 + ", ".join(f"{k[s]} {LABEL[s]}" for s in STATUSES) + f" (formalised in Lean: {pct(k['formalised'] + k['partial'], len(xs))}). "
                 + (f"Articles: {x['covered']:,} of {x['total']:,} covered ({pct(x['covered'], x['total'])}), "
                    f"{x['partly']:,} partly, in the {x['listed']} of {x['modelled']} modelled acts that have an "
                    f"article list; {x['complete']} complete. " if x["listed"] else "")
                 + f"Cross-references checked, not counted as coverage: {sum(1 for a in xs if a['xref'])}. "
                 + f"Commission acts in this chapter: {len(cs)}.")
        o.append("")
        o.append("Citations: acts/case law. Other chapters: all chapters of the act's directory codes. "
                 "Articles: articles covered/articles in force (see Methodology in COVERAGE.md); "
                 "blank when the act has no article list.")
        o.append("")
        cur = None
        for a in xs:
            if a["subchapter"] != cur:
                cur = a["subchapter"]
                sub = [b for b in xs if b["subchapter"] == cur]
                o += ["", f"## {cur[:2]}.{cur[2:]} {labels.get(cur, '')}".rstrip() if cur else "## (no subchapter)", "",
                      f"{len(sub)} acts, {sum(1 for b in sub if b['status'] == 'todo')} to do.", "",
                      "| CELEX | Act | By | Short title | Chapters | Citations | Articles | Status |",
                      "|---|---|---|---|---|---:|---|---|"]
            o.append(act_row(a, ("celex", "act", "by", "title", "chapters", "cit", "articles", "status")))
        if cs:
            top = sorted(cs, key=lambda a: -(a["cit3"] + a["cit6"]))[:15]
            o += ["", "## Most cited Commission acts of this chapter", "",
                  f"The 15 most cited of {len(cs)}; the full list is in `tools/coverage/data/acts.tsv`.", "",
                  "| CELEX | Act | By | Short title | Chapters | Citations | Articles | Status |",
                  "|---|---|---|---|---|---:|---|---|"]
            o += [act_row(a, ("celex", "act", "by", "title", "chapters", "cit", "articles", "status")) for a in top]
        o.append("")
        with open(os.path.join(d, f"{slug(ch, labels)}.md"), "w") as f:
            f.write("\n".join(o))

    with open(os.path.join(DATA, "acts.tsv"), "w") as f:
        f.write("celex\tact\tgroup\tby\tresource_type\tstatus\tprimary_code\tchapter\tcodes\tcited_by_acts\tcited_in_case_law\ttitle\n")
        for a in sorted(acts, key=lambda a: a["celex"]):
            f.write("\t".join([a["celex"], act_number(a["celex"]), a["group"], a["by"], ",".join(sorted(a["rt"])),
                               a["status"], primary_code(a["codes"]), a["chapter"], ",".join(sorted(a["codes"])),
                               str(a["cit3"]), str(a["cit6"]), a["title"].replace("\t", " ")]) + "\n")

    # extras.py reads acts.tsv, so it runs after it is written
    out[methodology_at:methodology_at] = extras.run(modelled=MODELLED, date=DATE).rstrip("\n").split("\n") + [""]
    with open(os.path.join(ROOT, "COVERAGE.md"), "w") as f:
        f.write("\n".join(out))


def bar(n, d, width=40):
    k = round(width * n / d) if d else 0
    if n and not k:
        k = 1
    return "[" + "#" * k + "." * (width - k) + "]"


def complete_chapters(main, labels=None):
    """Chapters none of whose acts is still to do."""
    chs = sorted({a["chapter"] for a in main})
    out = []
    for ch in chs:
        xs = [a for a in main if a["chapter"] == ch]
        if xs and all(a["status"] != "todo" for a in xs):
            out.append(f"{ch} {labels.get(ch, '')}".strip() if labels else ch)
    return out


def progress_svg(main, dark=False):
    """A progress card for the README (light or dark variant)."""
    n = len(main)
    c = status_counts(main)
    f, pa = c["formalised"], c["partial"]
    done = f + pa
    st = art_stats(main)
    comp = st["complete"]
    core = f - comp
    xr = sum(1 for a in main if a["xref"])
    step = 50 if done < 200 else 100
    goal = (done // step + 1) * step
    bg, border = ("#0d1117", "#30363d") if dark else ("#ffffff", "#d0d7de")
    ink, muted, track = ("#e6edf3", "#8b949e", "#21262d") if dark else ("#1f2328", "#6e7781", "#eef1f4")
    dgreen, green, amber, blue = (("#2ea043", "#7ee787", "#d29922", "#4493f8") if dark
                                  else ("#1a5e2a", "#7cc68a", "#c98a12", "#2457c5"))
    W, x0, bw = 640, 32, 576
    sans = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
    serif = "Georgia, 'Times New Roman', serif"
    def num(v):
        return f"{v:,}"
    def seg(x, w, col):
        return f'<rect x="{x:.2f}" y="176" width="{w:.2f}" height="18" fill="{col}"/>' if w > 0 else ""
    ws = [max(bw * k / n, 3 if k else 0) for k in (comp, core, pa)]
    xs = [x0, x0 + ws[0], x0 + ws[0] + ws[1]]
    full = complete_chapters(main)
    notes = [f"Basic regulations and directives in force on {DATE}.",
             "Articles: covered articles of the started acts, from their consolidated texts."]
    if full:
        notes.append(f'Chapters with every act started: {", ".join(full)} (of 20).')
    ex = json.load(open(os.path.join(DATA, "extras.json")))
    tr, cx = ex["treaties"], ex["crossref"]["all"]
    rows = [("Commission acts modelled", ex["commission"]["modelled"], ex["commission"]["total"]),
            ("TFEU articles cited", tr["TFEU"]["cited"], tr["TFEU"]["total"]),
            ("TEU articles cited", tr["TEU"]["cited"], tr["TEU"]["total"]),
            ("Charter articles cited", tr["Charter"]["cited"], tr["Charter"]["total"]),
            ("Euratom Treaty articles cited", tr["Euratom"]["cited"], tr["Euratom"]["total"]),
            ("Acts with cross-references checked", xr, n),
            ("Dangling-reference candidates reviewed", cx["reviewed"], cx["operative_candidates"])]
    H = 350 + 20 * len(notes) + 60 + 26 * len(rows) + 24
    legend = [(dgreen, f"{num(comp)} complete", 0), (green, f"{num(core)} core provisions", 130),
              (amber, f"{num(pa)} partial", 310), (track, f"{num(n - done)} to do", 430)]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{done} of {n} EU acts started in Lean ({pct(done, n)}), {comp} complete; {alt_articles(main)}">',
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{bg}" stroke="{border}" stroke-width="1.5"/>',
        f'<text x="{x0}" y="56" font-family="{serif}" font-size="26" fill="{ink}">EU law in Lean: {num(n)} acts in force</text>',
        f'<text x="{x0}" y="118" font-family="{serif}" font-size="44" fill="{ink}">{100 * done / n:.1f}%</text>',
        f'<text x="{x0}" y="146" font-family="{sans}" font-size="15" fill="{muted}">acts started ({num(done)} of {num(n)})</text>',
        f'<text x="{x0 + 300}" y="118" font-family="{serif}" font-size="44" fill="{ink}">{100 * st["covered"] / st["total"]:.1f}%</text>',
        f'<text x="{x0 + 300}" y="146" font-family="{sans}" font-size="15" fill="{muted}">of their articles covered ({num(st["covered"])} of {num(st["total"])})</text>',
        '<defs><clipPath id="bar"><rect x="32" y="176" width="576" height="18" rx="9"/></clipPath></defs>',
        f'<rect x="{x0}" y="176" width="{bw}" height="18" rx="9" fill="{track}"/>',
        f'<g clip-path="url(#bar)">{seg(xs[0], ws[0], dgreen)}{seg(xs[1], ws[1], green)}{seg(xs[2], ws[2], amber)}</g>',
    ]
    for col, label, dx in legend:
        stroke = f' stroke="{border}"' if col == track else ""
        out.append(f'<rect x="{x0 + dx}" y="214" width="13" height="13" rx="3" fill="{col}"{stroke}/>')
        out.append(f'<text x="{x0 + dx + 20}" y="226" font-family="{sans}" font-size="15" fill="{ink}">{label}</text>')
    out += [f'<text x="{x0}" y="{262 + 20 * i}" font-family="{sans}" font-size="14" fill="{muted}">{t}</text>'
            for i, t in enumerate(notes)]
    y = 262 + 20 * len(notes) + 30
    out.append(f'<line x1="{x0}" y1="{y - 8}" x2="{x0 + bw}" y2="{y - 8}" stroke="{border}"/>')
    out.append(f'<text x="{x0}" y="{y + 18}" font-family="{serif}" font-size="19" fill="{ink}">Beyond basic acts</text>')
    y += 46
    for label, k, d in rows:
        w = max(150 * k / d, 2 if k else 0)
        out += [f'<text x="{x0}" y="{y}" font-family="{sans}" font-size="14" fill="{ink}">{label}</text>',
                f'<rect x="{x0 + 300}" y="{y - 10}" width="150" height="10" rx="5" fill="{track}"/>',
                f'<rect x="{x0 + 300}" y="{y - 10}" width="{w:.2f}" height="10" rx="5" fill="{blue}"/>',
                f'<text x="{x0 + 462}" y="{y}" font-family="{sans}" font-size="14" fill="{muted}">{num(k)} of {num(d)}</text>']
        y += 26
    cl = ex["case_law"]["distinct"]
    out.append(f'<text x="{x0}" y="{y}" font-family="{sans}" font-size="14" fill="{muted}">Also: {num(cl)} CJEU judgments cited; '
               f'{cx["hand_verified"]} stale references confirmed by hand.</text>')
    y += 44
    out += [
        f'<text x="{x0}" y="{y}" font-family="{sans}" font-size="16" fill="{ink}">Next milestone: '
        f'<tspan font-weight="700">{num(goal)}</tspan> acts started, {num(goal - done)} to go</text>',
        f'<rect x="{x0}" y="{y + 16}" width="200" height="8" rx="4" fill="{track}"/>',
        f'<rect x="{x0}" y="{y + 16}" width="{200 * done / goal:.2f}" height="8" rx="4" fill="{blue}"/>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def alt_articles(main):
    st = art_stats(main)
    return (f"articles: {st['covered']} of {st['total']} in modelled acts covered "
            f"({pct(st['covered'], st['total'])}), {st['complete']} acts complete")


def write_readme_progress(main):
    """Rewrite the progress block of README.md between its two markers."""
    n = len(main)
    c = status_counts(main)
    done = c["formalised"] + c["partial"]
    share = 100 * done / n if n else 0
    badge = (f"https://img.shields.io/badge/EU%20law%20formalised%20in%20Lean-"
             f"{done}%20of%20{n}%20acts%20%28{share:.1f}%25%29-blue")
    d = os.path.join(ROOT, "docs")
    os.makedirs(d, exist_ok=True)
    for name, dark in (("progress.svg", False), ("progress-dark.svg", True)):
        with open(os.path.join(d, name), "w") as fh:
            fh.write(progress_svg(main, dark))
    block = [
        "<!-- progress:start (generated by tools/coverage/coverage.py, do not edit) -->",
        "<a href=\"COVERAGE.md\"><picture>",
        "  <source media=\"(prefers-color-scheme: dark)\" srcset=\"docs/progress-dark.svg\">",
        f"  <img alt=\"Progress: {done} of {n} EU acts started in Lean ({pct(done, n)}); {alt_articles(main)}\" src=\"docs/progress.svg\" width=\"640\">",
        "</picture></a>",
        "",
        f"Out of the {n} basic regulations and directives of the Parliament and Council or of the "
        f"Council in force on {DATE}. Only formalisation in Lean counts: acts whose cross-references "
        "were checked but whose rules are not formalised count as to do. The article figure counts "
        "only the articles of modelled acts that have an article list. Details and the list of "
        "acts in [COVERAGE.md](COVERAGE.md).",
        "<!-- progress:end -->",
    ]
    path = os.path.join(ROOT, "README.md")
    text = open(path).read()
    start = text.find("<!-- progress:start")
    end = text.find("<!-- progress:end -->")
    if start < 0 or end < 0:
        log("WARNING: README.md has no progress markers; progress bar not written")
        return
    end += len("<!-- progress:end -->")
    with open(path, "w") as f:
        f.write(text[:start] + "\n".join(block) + text[end:])


def main():
    t0 = time.time()
    raw, labels, repertoire = load()
    ovr = overrides()
    xref = crossref_domains()
    excluded, acts = {}, []
    for c, a in raw.items():
        # CELLAR often keeps several end-of-validity dates (one per amendment); the latest counts
        eov = max(a["eov"]) if a["eov"] else "9999-12-31"
        if eov < TODAY:
            excluded[c] = f"end of validity {eov}"
            continue
        if c in ovr and not ovr[c].get("inForce", True) and ovr[c].get("effective", "") <= TODAY:
            excluded[c] = "override: not in force"
            continue
        if not re.match(r"^3\d{4}[RL]\d{4}$", c):
            excluded[c] = "CELEX with suffix"
            continue
        if AMEND_RE.match(subject(a["title"])):
            excluded[c] = "title: amending act"
            continue
        fill_agents(a)
        a["group"] = group_of(a)
        a["by"] = adopter(a)
        a["short"] = short_title(a["title"]) if a["title"] else "(no English title)"
        a["chapter"] = chapter_of(a)
        a["subchapter"] = subchapter_of(a)
        a["subname"] = labels.get(a["subchapter"], "")
        a["xref"] = xref.get(c, [])
        if c in MODELLED:
            a["status"] = MODELLED[c][0]
            a["art"] = articles.summary(c)
            if a["status"] == "partial" and a["art"] and a["art"]["complete"]:
                log(f"WARNING: {c} is partial in MODELLED but every article is covered")
        else:
            a["status"] = "todo"
            a["art"] = None
        acts.append(a)
    in_scope = {a["celex"] for a in acts}
    warnings = []
    for c, files in sorted(heading_acts().items()):
        if c in in_scope and c not in MODELLED:
            warnings.append(f"{c} is named in a module heading ({', '.join(sorted(files))}) but is not in MODELLED")
    for x in warnings:
        log("WARNING:", x)
    runtime = (f"Run: {stats['requests']} uncached SPARQL requests, "
               f"{time.time() - t0:.0f} s (cached reruns take a few seconds).")
    write(acts, labels, repertoire, excluded, warnings)
    write_readme_progress([a for a in acts if a["group"] == "main"])
    main_acts = [a for a in acts if a["group"] == "main"]
    log(f"{len(raw)} REP acts from CELLAR, {len(excluded)} excluded, {len(acts)} in scope, "
        f"{len(main_acts)} in the main list; {status_counts(main_acts)}")
    log(runtime)


if __name__ == "__main__":
    main()
