import EuLawLean.Time.Reg1182_71
import EuLawLean.AirPassenger.Reg261

/-!
# Regulation (EU) 2021/782: rail passengers' rights and obligations (recast)

## Sources

* Regulation (EU) 2021/782 of the European Parliament and of the Council of 29 April 2021 on
  rail passengers' rights and obligations (recast), OJ L 172, 17.5.2021, p. 1, CELEX 32021R0782,
  ELI <http://data.europa.eu/eli/reg/2021/782/oj>.
* Text used: the original Official Journal text, retrieved from CELLAR on 11 December 2026,
  <http://publications.europa.eu/resource/celex/32021R0782>. The only consolidated version
  CELLAR lists, 02021R0782-20210517, is dated the day of publication and is not served
  (HTTP 404). No amending act was found in the repository's CELLAR text cache
  (`tools/crossref/data/text/`), so the original text is used as the text in force.
* Regulation (EC) No 1371/2007 (OJ L 315, 3.12.2007, p. 14), the repealed predecessor, read for
  the old exemptions kept alive by Art. 2(3) (its Arts. 2 and 37).
* Time limits are computed with Regulation (EEC, Euratom) No 1182/71 (`EuLaw.Time.Reg1182_71`).
* The delay threshold of Regulation (EC) No 261/2004 (`EuLaw.AirPassenger.Reg261`) is reused for
  a comparison of rail and air compensation.

## Legal status on 11 December 2026

In force since 6 June 2021 and applicable since 7 June 2023 (Art. 41); Art. 6(4) applies from
7 June 2025. It repealed Regulation 1371/2007 with effect from 7 June 2023 (Art. 40).

Its references to Commission Regulation (EU) No 454/2011 (TAP TSI), for example in Arts. 6(3),
8 and 9(3), are to be read as references to Commission Implementing Regulation (EU) 2026/253
(TEL TSI), which repealed it (Art. 25 of Regulation 2026/253). This does not affect the rules
modelled here.

Background: under Art. 17 of Regulation 1371/2007 a railway undertaking could not exclude
compensation for delay caused by force majeure (Court of Justice, C-509/11
*ÖBB-Personenverkehr*, judgment of 26 September 2013, operative part, point 2). Art. 19(10) of
this Regulation now provides such an exclusion; it is modelled below.

## Modelled

* Art. 2: scope, the exemptions of Art. 2(2), (4), (5) and (6) with the limits of Art. 2(8),
  the dated phase-outs (7 June 2028, 7 June 2030) and the old exemptions of Art. 2(3).
* Art. 3: the service categories (points 12 to 16) and delay at the final destination
  (point 17), as far as the rules below use them.
* Art. 6: the bicycle refusal rights (para. 1) and the number of bicycle places (para. 4).
* Art. 7: rights cannot be waived; more favourable terms prevail.
* Art. 11(4): persons with disabilities buying on board at no extra cost.
* Art. 12: through-tickets, liability for missed connections, the 75 % compensation owed by
  ticket vendors and tour operators, the separate-contract notice and the 30-day payment.
* Art. 15: advance payments (15 days, at least EUR 21 000 on death, offset and return).
* Art. 18: the 60-minute trigger, the three options, self-re-routing after 100 minutes, the
  30-day reimbursement.
* Art. 19: compensation of 25 % (60 to 119 minutes) and 50 % (120 minutes or more), the price
  base for single, return and multi-leg tickets, delay outside the Union, the threshold of at
  most EUR 4, the exclusions of Art. 19(9) and (10), payment within one month.
* Art. 20: assistance (meals, accommodation capped at three nights for Art. 19(10) causes,
  transport from a blocked train).
* Arts. 21 to 25: tickets at no extra cost, written reasons within five working days, the
  accompanying person, the notification period (24 hours, up to 36 until 30 June 2026),
  multi-journey notifications, presentation at the designated point (at most 60 minutes, else
  30 minutes), compensation for mobility equipment.
* Arts. 28 and 33: complaint mechanism threshold, the complaint time limits and the competent
  body; Art. 32(2): time limit for information to the enforcement body; Art. 31(4): Cyprus and
  Malta.
* Arts. 29(2), 37(2), 39, 40 and 41: report dates, delegation period, repeal and application.

Not modelled: the liability rules of Chapter III, which Art. 13 refers to Annex I (CIV Uniform
Rules), and Art. 17, which refers to CIV Art. 32 (Annex I); the qualitative information duties
(Arts. 8 to 10, 22(1), 30); service quality contents (Annex III); the enforcement organisation
(Arts. 31(1) to (3), 34, 35); season-ticket compensation arrangements of Art. 19(2), which are
left to each railway undertaking.

## Assumptions

* "Until D" (Art. 2(3), 2(5), 2(8)) means up to and excluding D. This matches Art. 2(3), second
  sentence: old urban and regional exemptions are "valid until 7 June 2023", the day this
  Regulation starts to apply, so they never overlap with it. "Not beyond D" (Art. 24(a)) means
  up to and including D. On either reading the two answers differ only on D itself.
* An exemption "covers" a provision when it may disapply all of it: a whole article is covered
  only if every paragraph of it is (so a regional exemption never covers the whole of Art. 12).
* Art. 2(8) limits only exemptions under Art. 2(6)(a). Exemptions under Art. 2(6)(b) (services
  a significant part of which is operated outside the Union) may cover every provision,
  Arts. 13 and 14 included.
* The additional domestic exemption of Art. 2(4) runs from the expiry of the old exemption, for
  at most five years (`Date.addMonths 60`).
* Compensation (Art. 19) is computed on whole cents and rounded down. The text sets a minimum
  ("the minimum compensation ... shall be"), so rounding down can fall short of the exact
  percentage by less than one cent (`rawAmount_shortfall`).
* The threshold of Art. 19(8) removes amounts strictly below it ("under which payments ... will
  not be paid").
* The delay is the arrival delay at the final destination (Art. 3(17)); a delay that the
  railway undertaking shows occurred outside the Union is subtracted (Art. 19(4)).
* Art. 19(10): whether the cause directly caused, or was inherently linked with, the delay and
  whether the undertaking took the required care are inputs. Strikes by the undertaking's own
  staff, acts of other undertakings on the same infrastructure and acts of infrastructure or
  station managers never excuse: the last subparagraph removes them from point (c), and being
  connected with the operation of the railway they are not point (a) circumstances either.
* Art. 19(3), last sentence ("in proportion to the full price"): the share of the delayed leg is
  an input (for example by distance).
* Art. 18(1): the choice is triggered by an expected arrival delay of 60 minutes or more; a
  cancellation or a missed connection is a moment at which that delay is assessed, not a
  trigger on its own (`cancellation_assistance_without_choice`). Art. 20(2), by contrast, names
  cancellation as a trigger.
* Art. 24(a): the date that decides whether a 36-hour notification period may still apply is
  the date on which assistance is needed. A stipulated presentation time longer than the
  60-minute maximum of Art. 24(e) counts as 60 minutes.
* Art. 6(4): a plan under Art. 6(5) may set a number of bicycle places below four; the four
  places are a fallback. A Member State number above four replaces both.
-/

namespace EuLaw.Transport.RailPassengers

open EuLaw.Time EuLaw.Time.Reg1182_71

/-! Amounts are natural numbers of euro cents and durations natural numbers of minutes, so that
`omega` sees them directly. -/

/-! ## Arts. 39 to 41: dates -/

/-- Art. 41: publication in the Official Journal (OJ L 172, 17.5.2021), from which the entry into
    force is counted. -/
def publication : Date := ⟨2021, 5, 17⟩

/-- Art. 41, first paragraph: entry into force on the twentieth day following publication. -/
def entryIntoForce : Date := publication.addDays 20

/-- Art. 41, second paragraph: application from 7 June 2023. -/
def applicationDate : Date := ⟨2023, 6, 7⟩

/-- Art. 41, third paragraph: Art. 6(4) (bicycle places) applies from 7 June 2025. -/
def bicyclePlacesDate : Date := ⟨2025, 6, 7⟩

/-- Art. 40: Regulation 1371/2007 is repealed with effect from 7 June 2023. -/
def repealOf1371 : Date := ⟨2023, 6, 7⟩

/-- Art. 39: Commission report on implementation by 7 June 2026. -/
def commissionReportDate : Date := ⟨2026, 6, 7⟩

/-- Art. 41, first paragraph: entry into force on 6 June 2021. -/
theorem entryIntoForce_eq : entryIntoForce = ⟨2021, 6, 6⟩ := by decide

/-- Art. 40 and Art. 41: the old Regulation stops applying on the day the new one starts. -/
theorem repeal_eq_application : repealOf1371 = applicationDate := rfl

/-- Art. 41: whether a provision applies on a date. Art. 6(4) applies from 7 June 2025, every
    other provision from 7 June 2023. -/
def appliesOn (d : Date) (art6para4 : Bool := false) : Bool :=
  if art6para4 then decide (bicyclePlacesDate ≤ d) else decide (applicationDate ≤ d)

/-- Art. 29(2): railway undertakings publish service quality reports by 30 June 2023 and every
    two years thereafter; `k` counts the reports from 0. -/
def qualityReportDue (k : Nat) : Date := ⟨2023 + 2 * k, 6, 30⟩

/-- Art. 37(2): the delegation runs for five years from 6 June 2021 and is tacitly extended for
    periods of the same length unless Parliament or Council opposes. End of period `k`
    (0-based) if never opposed. -/
def delegationPeriodEnd (k : Nat) : Date := (⟨2021, 6, 6⟩ : Date).addMonths (60 * (k + 1))

/-- Art. 37(2): the Commission report is due nine months before the end of the first period. -/
def delegationReportDue : Date := ⟨2025, 9, 6⟩

/-- Art. 37(2): Parliament or Council must oppose the tacit extension at the latest three months
    before the end of the period. -/
def delegationObjectionDeadline : Date := ⟨2026, 3, 6⟩

/-- Art. 37(2): the first delegation period ends on 6 June 2026. -/
theorem delegationPeriodEnd_zero : delegationPeriodEnd 0 = ⟨2026, 6, 6⟩ := by decide

/-- Art. 37(2): the Commission report is due nine months before the end of the delegation period. -/
theorem delegationReportDue_spec : delegationReportDue.addMonths 9 = delegationPeriodEnd 0 := by
  decide

/-- Art. 37(2): the objection deadline is three months before the end of the delegation period. -/
theorem delegationObjection_spec :
    delegationObjectionDeadline.addMonths 3 = delegationPeriodEnd 0 := by decide

/-! ## Art. 2: scope and exemptions -/

/-- Art. 2(1): the Regulation applies to international and domestic journeys and services in
    the Union provided by railway undertakings licensed under Directive 2012/34/EU. -/
def inScope (licensedUndertaking withinUnion : Bool) : Bool := licensedUndertaking && withinUnion

/-- Art. 3(12) to (16): service categories. A long-distance service is one that is not urban,
    suburban or regional (point 15). -/
inductive ServiceType where
  | urban
  | suburban
  | regional
  | longDistance
  deriving DecidableEq, Repr

/-- A provision of the Regulation, as fine as Art. 2 needs: a whole article, one paragraph, or
    one point of a paragraph. -/
inductive Provision where
  | art (n : Nat)
  | para (n p : Nat)
  | point (n p : Nat) (c : Char)
  deriving DecidableEq, Repr

/-- Helper for Art. 2(6) to (8): the article a provision belongs to. -/
def Provision.article : Provision → Nat
  | .art n | .para n _ | .point n _ _ => n

/-- Art. 2(2) and (6) to (8): exemptions a Member State may grant. -/
inductive Exemption where
  /-- Art. 2(2): services operated strictly for historical or touristic use. -/
  | historicOrTouristic
  /-- Art. 2(6)(a): urban or suburban services. -/
  | urbanSuburban
  /-- Art. 2(6)(a): regional services. -/
  | regional
  /-- Art. 2(6)(b): international services of which a significant part, including at least one
      scheduled stop, is operated outside the Union. -/
  | partlyOutsideUnion
  /-- Art. 2(4): additional exemption of domestic services whose exemption under Art. 2(4) of
      Regulation 1371/2007 expires on `oldExpiry` (first day no longer covered); the additional
      period ends on `additionalEnd` (first day no longer covered). -/
  | domesticAdditional (oldExpiry additionalEnd : Date)
  /-- Art. 2(5): Art. 10 where it is not technically feasible for the infrastructure manager to
      distribute real-time data. -/
  | realTimeData
  deriving DecidableEq, Repr

/-- Art. 2(2), second sentence: Arts. 13 and 14 (liability and insurance) stay applicable to
    historic and touristic services. -/
def historicKept : List Nat := [13, 14]

/-- Art. 2(8), first subparagraph: articles an Art. 2(6)(a) exemption never covers. -/
def coreKept : List Nat := [5, 11, 13, 14, 21, 22, 27, 28]

/-- Art. 2(8), second subparagraph: for regional services, also Arts. 6 and 12 and Chapter V
    (Arts. 21 to 26); Art. 18(3) is handled separately. -/
def regionalKept : List Nat := [6, 12, 21, 22, 23, 24, 25, 26]

/-- Art. 2(8), third subparagraph: regional exemptions from Arts. 12(1) and 18(3) may apply
    until 7 June 2028. -/
def regionalPhaseOutEnd : Date := ⟨2028, 6, 7⟩

/-- Art. 2(5): until 7 June 2030. -/
def realTimeDataEnd : Date := ⟨2030, 6, 7⟩

/-- Art. 12(1) or a point of it. -/
def isArt12Para1 : Provision → Bool
  | .para 12 1 | .point 12 1 _ => true
  | _ => false

/-- Provisions that contain Art. 18(3): Art. 18 as a whole, Art. 18(3) or a point of it. -/
def containsArt18Para3 : Provision → Bool
  | .art 18 | .para 18 3 | .point 18 3 _ => true
  | _ => false

/-- Art. 2(4): the provisions an additional domestic exemption may cover: Arts. 15, 17 and 19,
    points (a) and (b) of Art. 20(2) and Art. 30(2). -/
def domesticAdditionalCovers : Provision → Bool
  | .point 20 2 'a' | .point 20 2 'b' => true
  | .para 30 2 | .point 30 2 _ => true
  | p => [15, 17, 19].contains p.article

/-- Art. 2: whether exemption `e`, on date `d`, may disapply all of provision `p`. -/
def exemptible (e : Exemption) (d : Date) (p : Provision) : Bool :=
  match e with
  | .historicOrTouristic => !historicKept.contains p.article
  | .urbanSuburban => !coreKept.contains p.article
  | .regional =>
      !coreKept.contains p.article &&
      (if isArt12Para1 p then decide (d < regionalPhaseOutEnd)
       else if containsArt18Para3 p then decide (d < regionalPhaseOutEnd)
       else !regionalKept.contains p.article)
  | .partlyOutsideUnion => true
  | .domesticAdditional oldExpiry additionalEnd =>
      domesticAdditionalCovers p && decide (oldExpiry ≤ d) && decide (d < additionalEnd)
  | .realTimeData => p.article == 10 && decide (d < realTimeDataEnd)

/-- Art. 2(4): the additional period lasts no more than five years after the old expiry. -/
def Exemption.WellFormed : Exemption → Prop
  | .domesticAdditional oldExpiry additionalEnd => additionalEnd ≤ oldExpiry.addMonths 60
  | _ => True

instance (e : Exemption) : Decidable e.WellFormed := by
  cases e <;> unfold Exemption.WellFormed <;> infer_instance

/-- Art. 2(2): an exemption for historic or touristic services never touches liability and
    insurance (Arts. 13 and 14). -/
theorem historic_keeps_liability (d : Date) (p : Provision) (h : p.article = 13 ∨ p.article = 14) :
    exemptible .historicOrTouristic d p = false := by
  rcases h with h | h <;> simp [exemptible, historicKept, h]

/-- Art. 2(8): an urban, suburban or regional exemption never covers Arts. 5, 11, 13, 14, 21,
    22, 27 and 28. -/
theorem urban_keeps_core (d : Date) (p : Provision) (h : p.article ∈ coreKept) :
    exemptible .urbanSuburban d p = false ∧ exemptible .regional d p = false := by
  simp [exemptible, h]

/-- Art. 2(8), second subparagraph: a regional exemption never covers Chapter V (Arts. 21 to 26). -/
theorem regional_keeps_chapterV (d : Date) (p : Provision)
    (h1 : 21 ≤ p.article) (h2 : p.article ≤ 26) : exemptible .regional d p = false := by
  have hp : isArt12Para1 p = false := by
    cases p with
    | art n => rfl
    | para n q => simp [Provision.article] at h1; unfold isArt12Para1; split <;> simp_all
    | point n q c => simp [Provision.article] at h1; unfold isArt12Para1; split <;> simp_all
  have hq : containsArt18Para3 p = false := by
    cases p with
    | art n => simp [Provision.article] at h1; unfold containsArt18Para3; split <;> simp_all
    | para n q => simp [Provision.article] at h1; unfold containsArt18Para3; split <;> simp_all
    | point n q c => simp [Provision.article] at h1; unfold containsArt18Para3; split <;> simp_all
  have hk : p.article ∈ regionalKept := by
    have : p.article = 21 ∨ p.article = 22 ∨ p.article = 23 ∨ p.article = 24 ∨
        p.article = 25 ∨ p.article = 26 := by omega
    rcases this with h | h | h | h | h | h <;> simp [regionalKept, h]
  simp [exemptible, hp, hq, hk]

/-- Art. 2(8), third subparagraph: a regional exemption from Art. 12(1) is possible exactly
    before 7 June 2028. -/
theorem regional_art12_1 (d : Date) :
    exemptible .regional d (.para 12 1) = decide (d < regionalPhaseOutEnd) := by
  simp [exemptible, coreKept, Provision.article, isArt12Para1]

/-- The same for Art. 18(3) (self-re-routing). -/
theorem regional_art18_3 (d : Date) :
    exemptible .regional d (.para 18 3) = decide (d < regionalPhaseOutEnd) := by
  simp [exemptible, coreKept, Provision.article, isArt12Para1, containsArt18Para3]

/-- Art. 2(8): the rest of Art. 12 (for example the 75 % vendor liability of Art. 12(4)) is never
    exemptible for regional services, not even before 2028. -/
theorem regional_keeps_art12_4 (d : Date) : exemptible .regional d (.para 12 4) = false := by
  simp [exemptible, coreKept, regionalKept, Provision.article, isArt12Para1, containsArt18Para3]

/-- Art. 2(6) to (8): a regional exemption is never wider than an urban or suburban one. -/
theorem regional_le_urban (d : Date) (p : Provision) (h : exemptible .regional d p = true) :
    exemptible .urbanSuburban d p = true := by
  simp only [exemptible, Bool.and_eq_true] at h ⊢
  exact h.1

/-- Counterexample: Art. 2(8) protects Arts. 13 and 14 only against Art. 2(6)(a) exemptions; an
    exemption for services largely outside the Union may cover liability too. -/
theorem partlyOutsideUnion_may_cover_liability (d : Date) :
    exemptible .partlyOutsideUnion d (.art 13) = true ∧
    exemptible .urbanSuburban d (.art 13) = false := by
  simp [exemptible, coreKept, Provision.article]

/-- Art. 2(5): the real-time data exemption ends on 7 June 2030. -/
theorem realTimeData_ends (d : Date) (p : Provision) (h : realTimeDataEnd ≤ d) :
    exemptible .realTimeData d p = false := by
  have : ¬ d < realTimeDataEnd := by
    intro h'
    change d.toDays < realTimeDataEnd.toDays at h'
    change realTimeDataEnd.toDays ≤ d.toDays at h
    omega
  simp [exemptible, this]

/-- Art. 2(4): re-routing and reimbursement (Art. 18) can never be disapplied by an additional
    domestic exemption. -/
theorem domesticAdditional_keeps_art18 (o e d : Date) (p : Provision) (h : p.article = 18) :
    exemptible (.domesticAdditional o e) d p = false := by
  cases p with
  | art n =>
      simp [Provision.article] at h; subst h
      simp [exemptible, domesticAdditionalCovers, Provision.article]
  | para n q =>
      simp [Provision.article] at h; subst h
      simp [exemptible, domesticAdditionalCovers, Provision.article]
  | point n q c =>
      simp [Provision.article] at h; subst h
      simp [exemptible, domesticAdditionalCovers, Provision.article]

/-- Art. 2(4): an additional domestic exemption never covers the whole of Art. 20(2): point (c)
    (transport from a blocked train) stays. -/
theorem domesticAdditional_keeps_art20_2c (o e d : Date) :
    exemptible (.domesticAdditional o e) d (.point 20 2 'c') = false ∧
    exemptible (.domesticAdditional o e) d (.para 20 2) = false := by
  constructor <;> rfl

/-- Art. 2(4): a well-formed additional exemption applies only within five years of the old
    expiry. -/
theorem domesticAdditional_within_five_years (o e d : Date) (p : Provision)
    (hw : (Exemption.domesticAdditional o e).WellFormed)
    (h : exemptible (.domesticAdditional o e) d p = true) : d < o.addMonths 60 := by
  simp only [exemptible, Bool.and_eq_true, decide_eq_true_eq] at h
  have h1 : d.toDays < e.toDays := h.2
  have h2 : e.toDays ≤ (o.addMonths 60).toDays := hw
  show d.toDays < (o.addMonths 60).toDays
  omega

/-- Art. 2(3), second sentence: old urban, suburban and regional exemptions under Art. 2(5) of
    Regulation 1371/2007 remain valid until 7 June 2023. -/
def oldUrbanRegionalExemptionEnd : Date := ⟨2023, 6, 7⟩

/-- They lapse on the day this Regulation starts to apply: under it they never had effect. -/
theorem oldUrbanRegional_spent : oldUrbanRegionalExemptionEnd = applicationDate := rfl

/-- Art. 2(3), first sentence, with Art. 2(4) of Regulation 1371/2007 (exemptions of domestic
    services for periods of no longer than five years): if the old exemption kept alive by
    Art. 2(3) runs from a date before 6 June 2021 (hypothesis `hs`) for at most five years, it
    ends by 5 June 2026, and any additional exemption under Art. 2(4) ends by 5 June 2031.
    A renewal running from a later date falls outside hypothesis `hs`. -/
theorem domestic_exemptions_end_by_2031 (start oldExpiry additionalEnd : Date)
    (hsv : start.Valid) (hov : oldExpiry.Valid)
    (hs : start < ⟨2021, 6, 6⟩) (ho : oldExpiry ≤ start.addMonths 60)
    (hw : (Exemption.domesticAdditional oldExpiry additionalEnd).WellFormed) :
    oldExpiry ≤ ⟨2026, 6, 5⟩ ∧ additionalEnd ≤ ⟨2031, 6, 5⟩ := by
  have hb : start ≤ (⟨2021, 6, 5⟩ : Date) := by
    have : (⟨2021, 6, 6⟩ : Date).toDays = (⟨2021, 6, 5⟩ : Date).toDays + 1 := by decide
    change start.toDays < (⟨2021, 6, 6⟩ : Date).toDays at hs
    show start.toDays ≤ (⟨2021, 6, 5⟩ : Date).toDays
    omega
  have h1 := Date.addMonths_mono hsv (by decide) hb 60
  have e1 : (⟨2021, 6, 5⟩ : Date).addMonths 60 = ⟨2026, 6, 5⟩ := by decide
  rw [e1] at h1
  have hoe : oldExpiry ≤ (⟨2026, 6, 5⟩ : Date) := by
    have h1' : (start.addMonths 60).toDays ≤ (⟨2026, 6, 5⟩ : Date).toDays := h1
    have ho' : oldExpiry.toDays ≤ (start.addMonths 60).toDays := ho
    show oldExpiry.toDays ≤ (⟨2026, 6, 5⟩ : Date).toDays
    omega
  refine ⟨hoe, ?_⟩
  have h2 := Date.addMonths_mono hov (by decide) hoe 60
  have e2 : (⟨2026, 6, 5⟩ : Date).addMonths 60 = ⟨2031, 6, 5⟩ := by decide
  rw [e2] at h2
  have hw' : additionalEnd.toDays ≤ (oldExpiry.addMonths 60).toDays := hw
  have h2' : (oldExpiry.addMonths 60).toDays ≤ (⟨2031, 6, 5⟩ : Date).toDays := h2
  show additionalEnd.toDays ≤ (⟨2031, 6, 5⟩ : Date).toDays
  omega

/-! ## Disruption causes (Art. 19(10)) -/

/-- Art. 19(10): what caused, or was inherently linked with, a delay, missed connection or cancellation. -/
inductive Cause where
  /-- Ordinary causes connected with the operation of the railway (rolling stock failure, staff
      shortage, and the like). -/
  | operational
  /-- Art. 19(10)(a): extraordinary circumstances not connected with the operation of the
      railway, such as extreme weather, major natural disasters or major public health crises;
      `unavoidable` if the undertaking, having taken the required care, could neither avoid
      them nor prevent their consequences. -/
  | extraordinary (unavoidable : Bool)
  /-- Art. 19(10)(b): fault on the part of the passenger. -/
  | passengerFault
  /-- Art. 19(10)(c): behaviour of a third party (persons on the track, cable theft, on-board
      emergencies, law enforcement, sabotage, terrorism), `unavoidable` as in point (a). -/
  | thirdParty (unavoidable : Bool)
  /-- Strike by the undertaking's own personnel. -/
  | ownStaffStrike
  /-- Act or omission of another undertaking using the same railway infrastructure. -/
  | otherUndertakingSameInfrastructure
  /-- Act or omission of the infrastructure manager or a station manager. -/
  | infrastructureOrStationManager
  deriving DecidableEq, Repr

/-- Art. 19(10): whether the cause frees the railway undertaking from paying compensation. -/
def Cause.excuses : Cause → Bool
  | .extraordinary u => u
  | .passengerFault => true
  | .thirdParty u => u
  | _ => false

/-- Art. 19(10), last subparagraph: strikes of own staff, other undertakings on the same
    infrastructure and infrastructure or station managers never excuse. -/
theorem excluded_causes_never_excuse :
    Cause.ownStaffStrike.excuses = false ∧
    Cause.otherUndertakingSameInfrastructure.excuses = false ∧
    Cause.infrastructureOrStationManager.excuses = false := ⟨rfl, rfl, rfl⟩

/-- Art. 19(10)(a) and (c): an event the undertaking could have avoided never excuses. -/
theorem avoidable_never_excuses :
    (Cause.extraordinary false).excuses = false ∧ (Cause.thirdParty false).excuses = false :=
  ⟨rfl, rfl⟩

/-! ## Art. 18: reimbursement and re-routing -/

/-- Art. 18(1): the delay, reasonably expected at departure or on a missed connection or
    cancellation, from which the passenger must be offered the choice. -/
def reroutingThreshold : Nat := 60

/-- Art. 18(1): the passenger's choice. -/
inductive Art18Option where
  /-- Point (a): reimbursement of the full cost of the ticket (with a return service if the
      journey no longer serves its purpose). -/
  | reimbursement
  /-- Point (b): continuation or re-routing at the earliest opportunity. -/
  | rerouteEarliest
  /-- Point (c): continuation or re-routing at a later date at the passenger's convenience. -/
  | rerouteLater
  deriving DecidableEq, Repr

/-- Art. 18(1): the choice must be offered when arrival at the final destination is expected to
    be 60 minutes or more late. A cancellation as such does not trigger it. -/
def choiceOffered (expectedDelay : Nat) : Bool := decide (reroutingThreshold ≤ expectedDelay)

/-- Art. 18(1): the options offered, all three when triggered. -/
def optionsOffered (expectedDelay : Nat) : List Art18Option :=
  if choiceOffered expectedDelay then [.reimbursement, .rerouteEarliest, .rerouteLater] else []

/-- Art. 18(3), second subparagraph: 100 minutes from the scheduled departure. -/
def selfReroutingWindow : Nat := 100

/-- Art. 18(3): the passenger may book with other providers (rail, coach or bus) at the
    undertaking's cost if the undertaking allows it at the passenger's request (first
    subparagraph), or as of right if the re-routing options are not communicated within
    100 minutes of the scheduled departure (second subparagraph). `communicatedAfter` is the
    time of communication in minutes after the scheduled departure, `none` if never. The
    function is meant for a case where Art. 18(1) applies. -/
def maySelfReroute (communicatedAfter : Option Nat) (undertakingAllows : Bool) : Bool :=
  undertakingAllows ||
    match communicatedAfter with
    | none => true
    | some t => decide (selfReroutingWindow < t)

/-- Art. 18(5): reimbursement within 30 days after receipt of the request. -/
def reimbursementDeadline (hol : List Date) (request : Date) : Date :=
  periodEndDate hol request (.days 30)

/-- Art. 18(3): options communicated within 100 minutes leave self-re-routing to the
    undertaking's consent. -/
theorem selfReroute_needs_consent_within_window (t : Nat) (h : t ≤ 100) :
    maySelfReroute (some t) false = false := by
  have : ¬ (100 < t) := by omega
  simp [maySelfReroute, selfReroutingWindow, this]

/-- Art. 18(3): silence for more than 100 minutes always opens self-re-routing. -/
theorem selfReroute_after_window (t : Nat) (h : 100 < t) (allows : Bool) :
    maySelfReroute (some t) allows = true := by
  simp [maySelfReroute, selfReroutingWindow, h]

/-! ## Art. 19: compensation for delay -/

/-- Art. 19(1): the delay from which compensation is due. -/
def compensationThreshold : Nat := 60

/-- Art. 19(1): rate in basis points: 25 % for 60 to 119 minutes, 50 % for 120 minutes or more. -/
def compensationRate (delay : Nat) : Nat :=
  if 120 ≤ delay then 5000 else if 60 ≤ delay then 2500 else 0

/-- Art. 19(3): the price on which compensation is calculated. -/
inductive Fare where
  /-- The full price actually paid for the delayed service. -/
  | single (paid : Nat)
  /-- A return ticket: the price of the delayed leg if the ticket indicates it, otherwise half
      the price paid for the ticket. -/
  | returnTicket (ticketPrice : Nat) (legPrice : Option Nat)
  /-- Any other contract for two or more subsequent legs: the delayed leg's share
      `num / den` of the full price. -/
  | multiLeg (fullPrice : Nat) (num den : Nat)
  deriving DecidableEq, Repr

/-- Art. 19(3): the base price. -/
def Fare.base : Fare → Nat
  | .single p => p
  | .returnTicket _ (some leg) => leg
  | .returnTicket t none => t / 2
  | .multiLeg p num den => p * num / den

/-- Art. 19(1) to (3): the facts of a compensation claim. -/
structure DelayClaim where
  fare : Fare
  /-- Art. 3(17): arrival delay at the final destination stated on the ticket, in minutes. -/
  delay : Nat
  /-- Art. 19(4): the part of the delay the undertaking shows occurred outside the Union. -/
  delayOutsideUnion : Nat := 0
  /-- Art. 19(1): the ticket was reimbursed under Art. 18. -/
  reimbursedUnderArt18 : Bool := false
  /-- Art. 19(9): the passenger was informed of the delay before buying the ticket. -/
  informedBeforePurchase : Bool := false
  /-- Art. 19(10): the cause. -/
  cause : Cause := .operational
  deriving Repr

/-- Art. 19(4): the delay that counts. -/
def DelayClaim.countedDelay (c : DelayClaim) : Nat := c.delay - c.delayOutsideUnion

/-- Art. 19(1), (9) and (10): no reimbursement under Art. 18, not informed before purchase, no
    excusing cause. -/
def DelayClaim.entitled (c : DelayClaim) : Bool :=
  !c.reimbursedUnderArt18 && !c.informedBeforePurchase && !c.cause.excuses

/-- Art. 19(1) and (3): the percentage of the base, rounded down to the cent. -/
def rawAmount (base : Nat) (delay : Nat) : Nat := base * compensationRate delay / 10000

/-- Art. 19(8): the threshold may not exceed EUR 4 per ticket. -/
def maxThreshold : Nat := 400

/-- Art. 19(8): amounts under the undertaking's threshold are not paid. -/
def applyThreshold (threshold amount : Nat) : Nat := if amount < threshold then 0 else amount

/-- Art. 19: the compensation owed, with the undertaking's threshold (at most `maxThreshold`). -/
def compensation (threshold : Nat) (c : DelayClaim) : Nat :=
  if c.entitled then applyThreshold threshold (rawAmount c.fare.base c.countedDelay) else 0

/-- Art. 19(7): payment within one month after submission of the request. -/
def compensationDeadline (hol : List Date) (submission : Date) : Date :=
  periodEndDate hol submission (.months 1)

/-- Art. 19(1): the compensation rate is 0, 25 % or 50 % of the base price. -/
theorem compensationRate_cases (d : Nat) :
    compensationRate d = 0 ∨ compensationRate d = 2500 ∨ compensationRate d = 5000 := by
  unfold compensationRate
  by_cases h1 : 120 ≤ d <;> by_cases h2 : 60 ≤ d <;> simp [h1, h2]

/-- Art. 19(1): the compensation rate never decreases when the delay grows. -/
theorem compensationRate_mono {d₁ d₂ : Nat} (h : d₁ ≤ d₂) :
    compensationRate d₁ ≤ compensationRate d₂ := by
  unfold compensationRate
  by_cases a1 : 120 ≤ d₁ <;> by_cases a2 : 60 ≤ d₁ <;> by_cases b1 : 120 ≤ d₂ <;>
    by_cases b2 : 60 ≤ d₂ <;> simp [a1, a2, b1, b2] <;> omega

/-- Art. 19(1): no compensation below 60 minutes. -/
theorem compensationRate_lt_60 {d : Nat} (h : d < 60) : compensationRate d = 0 := by
  have h1 : ¬ 120 ≤ d := by omega
  have h2 : ¬ 60 ≤ d := by omega
  simp [compensationRate, h1, h2]

/-- Helper for Art. 19(1): the unrounded amount never decreases when the delay grows. -/
theorem rawAmount_mono (b : Nat) {d₁ d₂ : Nat} (h : d₁ ≤ d₂) :
    rawAmount b d₁ ≤ rawAmount b d₂ := by
  unfold rawAmount
  have hm := compensationRate_mono h
  have c1 := compensationRate_cases d₁
  have c2 := compensationRate_cases d₂
  generalize compensationRate d₁ = r1 at *
  generalize compensationRate d₂ = r2 at *
  rcases c1 with rfl | rfl | rfl <;> rcases c2 with rfl | rfl | rfl <;> omega

/-- Art. 19(1): never more than half of the base. -/
theorem two_mul_rawAmount_le (b d : Nat) : 2 * rawAmount b d ≤ b := by
  unfold rawAmount
  rcases compensationRate_cases d with e | e | e <;> rw [e] <;> omega

/-- Helper for Art. 19(1): rounding down falls short of the exact percentage by less than one cent. -/
theorem rawAmount_shortfall (b d : Nat) :
    b * compensationRate d < 10000 * (rawAmount b d + 1) := by
  unfold rawAmount
  rcases compensationRate_cases d with e | e | e <;> rw [e] <;> omega

/-- Art. 19(8): applying the minimum threshold never increases the amount. -/
theorem applyThreshold_le (t a : Nat) : applyThreshold t a ≤ a := by
  unfold applyThreshold; split <;> omega

/-- Art. 19(8): applying the minimum threshold is monotone in the amount. -/
theorem applyThreshold_mono (t : Nat) {a b : Nat} (h : a ≤ b) :
    applyThreshold t a ≤ applyThreshold t b := by
  unfold applyThreshold; split <;> split <;> omega

/-- Helper for Art. 19(1): entitlement does not depend on the length of the delay. -/
theorem entitled_delay (c : DelayClaim) (d : Nat) :
    ({ c with delay := d } : DelayClaim).entitled = c.entitled := rfl

/-- Art. 19(1): compensation never decreases when the delay grows. -/
theorem compensation_mono_delay (t : Nat) (c : DelayClaim) {d₁ d₂ : Nat} (h : d₁ ≤ d₂) :
    compensation t { c with delay := d₁ } ≤ compensation t { c with delay := d₂ } := by
  have e1 := entitled_delay c d₁
  have e2 := entitled_delay c d₂
  have hd : ({ c with delay := d₁ } : DelayClaim).countedDelay ≤
      ({ c with delay := d₂ } : DelayClaim).countedDelay := by
    simp only [DelayClaim.countedDelay]
    omega
  by_cases he : c.entitled = true
  · simp only [compensation, e1, e2, he, ↓reduceIte]
    exact applyThreshold_mono t (rawAmount_mono c.fare.base hd)
  · simp [compensation, e1, e2, he]

/-- Art. 19(1): compensation never exceeds 50 % of the base price. -/
theorem two_mul_compensation_le (t : Nat) (c : DelayClaim) :
    2 * compensation t c ≤ c.fare.base := by
  unfold compensation
  split
  · have h1 := applyThreshold_le t (rawAmount c.fare.base c.countedDelay)
    have h2 := two_mul_rawAmount_le c.fare.base c.countedDelay
    omega
  · omega

/-- Art. 19(1) and (9): no compensation for a delay under 60 minutes. -/
theorem compensation_lt_60 (t : Nat) (c : DelayClaim) (h : c.delay < 60) :
    compensation t c = 0 := by
  have hc : c.countedDelay < 60 := by simp only [DelayClaim.countedDelay]; omega
  unfold compensation rawAmount applyThreshold
  rw [compensationRate_lt_60 hc]
  split <;> simp

/-- Art. 19(10): an excusing cause removes compensation. -/
theorem compensation_excused (t : Nat) (c : DelayClaim) (h : c.cause.excuses = true) :
    compensation t c = 0 := by
  simp [compensation, DelayClaim.entitled, h]

/-- Art. 19(1): a ticket reimbursed under Art. 18 gives no compensation. -/
theorem compensation_reimbursed (t : Nat) (c : DelayClaim) (h : c.reimbursedUnderArt18 = true) :
    compensation t c = 0 := by
  simp [compensation, DelayClaim.entitled, h]

/-- Art. 19(1): without threshold and excuse, 120 minutes or more gives half the base (rounded down). -/
theorem compensation_120 (c : DelayClaim) (he : c.entitled = true) (h : 120 ≤ c.countedDelay) :
    compensation 0 c = c.fare.base * 5000 / 10000 := by
  simp [compensation, he, applyThreshold, rawAmount, compensationRate, h]

/-- Counterexample: a delay of 60 minutes or more does not always give a payment. With the
    maximum threshold of EUR 4, a EUR 10 ticket and a 60-minute delay give EUR 2.50, which is
    not paid (Art. 19(8)). -/
theorem threshold_cancels_small_claim :
    compensation maxThreshold { fare := .single 1000, delay := 60 } = 0 ∧
    compensation 0 { fare := .single 1000, delay := 60 } = 250 := by decide

/-- Art. 19(1): counterexample: compensation is not continuous in the delay: one more minute after 119
    doubles it. -/
theorem compensation_doubles_at_120 :
    compensation 0 { fare := .single 8000, delay := 119 } = 2000 ∧
    compensation 0 { fare := .single 8000, delay := 120 } = 4000 := by decide

/-- Counterexample: a long delay may give nothing when most of it occurred outside the Union
    (Art. 19(4)): 150 minutes late, 100 of them outside the Union. -/
theorem delay_outside_union :
    compensation 0 { fare := .single 8000, delay := 150, delayOutsideUnion := 100 } = 0 := by
  decide

/-- Art. 19(3): a return ticket without leg prices is compensated on half its price. -/
theorem return_without_leg_price (t : Nat) :
    (Fare.returnTicket t none).base = t / 2 := rfl

/-- Art. 19(1): comparison with air transport: rail compensation starts at 60 minutes, air compensation for
    delay under Reg 261/2004 at the three hours of `EuLaw.AirPassenger.Reg261.delayThreshold`. -/
theorem rail_threshold_lt_air : compensationThreshold < EuLaw.AirPassenger.Reg261.delayThreshold := by
  decide

/-- Art. 19(1): counterexample across modes: a 90-minute delay gives rail compensation but never air
    compensation under Reg 261/2004. -/
theorem ninety_minutes_rail_not_air (f : EuLaw.AirPassenger.Flight) :
    compensation 0 { fare := .single 8000, delay := 90 } = 2000 ∧
    EuLaw.AirPassenger.Reg261.compensation f (.delay 90) = 0 := by
  refine ⟨by decide, ?_⟩
  simp [EuLaw.AirPassenger.Reg261.compensation, EuLaw.AirPassenger.Reg261.triggers,
    EuLaw.AirPassenger.Reg261.delayThreshold, EuLaw.AirPassenger.hours]

/-! ## Art. 20: assistance -/

/-- Art. 20: the facts relevant to assistance. -/
structure AssistanceCase where
  /-- Delay in arrival or departure, in minutes. -/
  delay : Nat
  cancelled : Bool := false
  /-- Nights of stay that become necessary. -/
  nightsNeeded : Nat := 0
  /-- The train is blocked on the track. -/
  blockedOnTrack : Bool := false
  cause : Cause := .operational
  deriving Repr

/-- Art. 20(2): assistance is due for a delay of 60 minutes or more, or a cancellation. -/
def assistanceDue (a : AssistanceCase) : Bool := decide (60 ≤ a.delay) || a.cancelled

/-- Art. 20(2)(a): meals and refreshments. -/
def mealsDue (a : AssistanceCase) : Bool := assistanceDue a

/-- Art. 20(2)(b): accommodation for the nights needed; at most three nights when the stay is
    due to Art. 19(10) circumstances. -/
def hotelNights (a : AssistanceCase) : Nat :=
  if assistanceDue a then (if a.cause.excuses then min a.nightsNeeded 3 else a.nightsNeeded)
  else 0

/-- Art. 20(2)(c): transport from a train blocked on the track. -/
def blockedTrainTransportDue (a : AssistanceCase) : Bool := assistanceDue a && a.blockedOnTrack

/-- Art. 20(2)(a) and (c): the cause of the disruption never affects meals or transport from a
    blocked train; the Art. 19(10) defence removes only compensation. -/
theorem assistance_ignores_cause (a : AssistanceCase) (k : Cause) :
    mealsDue { a with cause := k } = mealsDue a ∧
    blockedTrainTransportDue { a with cause := k } = blockedTrainTransportDue a := ⟨rfl, rfl⟩

/-- Art. 20(2)(b): even under Art. 19(10) circumstances, accommodation covers the nights needed
    up to three. -/
theorem hotelNights_ge (a : AssistanceCase) (h : assistanceDue a = true) :
    min a.nightsNeeded 3 ≤ hotelNights a := by
  unfold hotelNights
  simp only [h, ↓reduceIte]
  split <;> omega

/-- Art. 20(2)(b): without an Art. 19(10) cause there is no cap on nights. -/
theorem hotelNights_no_cap (a : AssistanceCase) (h : assistanceDue a = true)
    (hc : a.cause.excuses = false) : hotelNights a = a.nightsNeeded := by
  simp [hotelNights, h, hc]

/-- Counterexample: a cancellation always triggers assistance (Art. 20(2)), but the Art. 18
    choice only if arrival is expected 60 minutes or more late. -/
theorem cancellation_assistance_without_choice :
    assistanceDue { delay := 30, cancelled := true } = true ∧ choiceOffered 30 = false := by
  decide

/-- Counterexample: under Art. 19(10) circumstances compensation can be zero while assistance is
    still due (storm: 180 minutes late, three nights needed). -/
theorem storm_assistance_without_compensation :
    compensation 0 { fare := .single 8000, delay := 180, cause := .extraordinary true } = 0 ∧
    hotelNights { delay := 180, nightsNeeded := 5, cause := .extraordinary true } = 3 ∧
    mealsDue { delay := 180, cause := .extraordinary true } = true := by decide

/-! ## Art. 12: through-tickets -/

/-- Art. 12: who sold the ticket or tickets. -/
inductive Seller where
  | railwayUndertaking
  | ticketVendor
  | tourOperator
  deriving DecidableEq, Repr

/-- Art. 12: a sale of tickets for a journey with one or more connections. -/
structure Sale where
  seller : Seller
  /-- Purchased in a single commercial transaction. -/
  singleTransaction : Bool
  /-- Art. 12(4): the vendor or tour operator combined the tickets on its own initiative. -/
  combinedOnOwnInitiative : Bool := false
  /-- Art. 12(5): the tickets (or another reproducible document) say that they are separate
      transport contracts, and the passenger was told so before the purchase. -/
  separateContractsNotice : Bool := false
  /-- Total amount paid for the transaction. -/
  amountPaid : Nat
  deriving Repr

/-- Art. 12(1): a sole railway undertaking (including wholly owned group undertakings) operating
    long-distance or regional services must offer a through-ticket for them. -/
def mustOfferThroughTicket (soleUndertaking : Bool) (services : List ServiceType) : Bool :=
  soleUndertaking && services.all (fun s => s == .regional || s == .longDistance)

/-- Art. 12(3) and (5): tickets bought from a railway undertaking in a single transaction are a
    through-ticket, and the undertaking is liable under Arts. 18 to 20 for missed connections,
    unless the separate-contract notice was given. -/
def undertakingLiableForConnections (s : Sale) : Bool :=
  s.seller == .railwayUndertaking && s.singleTransaction && !s.separateContractsNotice

/-- Art. 12(4) and (5): a ticket vendor or tour operator that combined tickets on its own
    initiative in a single transaction is liable for a missed connection, unless the
    separate-contract notice was given. -/
def vendorLiable (s : Sale) : Bool :=
  s.seller != .railwayUndertaking && s.singleTransaction && s.combinedOnOwnInitiative &&
    !s.separateContractsNotice

/-- Art. 12(4): reimbursement of the total amount plus compensation of 75 % of it. -/
def vendorPayout (s : Sale) : Nat :=
  if vendorLiable s then s.amountPaid + s.amountPaid * 7500 / 10000 else 0

/-- Art. 12(7): reimbursement and compensation within 30 days after receipt of the request. -/
def vendorPaymentDeadline (hol : List Date) (request : Date) : Date :=
  periodEndDate hol request (.days 30)

/-- Art. 12(5): the separate-contract notice removes both liabilities. -/
theorem separate_notice_no_liability (s : Sale) (h : s.separateContractsNotice = true) :
    undertakingLiableForConnections s = false ∧ vendorPayout s = 0 := by
  simp [undertakingLiableForConnections, vendorPayout, vendorLiable, h]

/-- Art. 12(3) and (4) never both apply: one sale has one liable seller. -/
theorem liabilities_exclusive (s : Sale) :
    !(undertakingLiableForConnections s && vendorLiable s) = true := by
  cases s with
  | mk seller st co sn a => cases seller <;> simp [undertakingLiableForConnections, vendorLiable]

/-- Art. 12(4): a liable vendor pays at least the full amount back, and at most 175 % of it. -/
theorem vendorPayout_bounds (s : Sale) (h : vendorLiable s = true) :
    s.amountPaid ≤ vendorPayout s ∧ 4 * vendorPayout s ≤ 7 * s.amountPaid := by
  simp only [vendorPayout, h, ↓reduceIte]
  omega

/-- Counterexample: the 50 % cap of Art. 19 does not bound every disruption payment: a vendor
    liable under Art. 12(4) for a EUR 80 transaction pays EUR 140. -/
theorem vendor_exceeds_art19_cap :
    vendorPayout
      { seller := .ticketVendor, singleTransaction := true, combinedOnOwnInitiative := true,
        amountPaid := 8000 } = 14000 := by decide

/-- Counterexample: a vendor that did not combine the tickets itself is not liable under
    Art. 12(4), even for a single transaction. -/
theorem vendor_not_combined :
    vendorPayout { seller := .ticketVendor, singleTransaction := true, amountPaid := 8000 } = 0 :=
  by decide

/-! ## Art. 6: bicycles -/

/-- Art. 6(1), third subparagraph: a bicycle reserved and refused without a duly justified
    reason gives the rights of Arts. 18, 19 and 20(2). -/
def bicycleRefusalRights (reserved refusedWithoutJustification : Bool) : Bool :=
  reserved && refusedWithoutJustification

/-- Art. 6(4): places for bicycles in new or majorly upgraded rolling stock (not restaurant,
    sleeping or couchette cars): the number in the Art. 6(5) plan, or four if there is none; a
    Member State number above four replaces it. -/
def bicyclePlacesRequired (planNumber memberStateNumber : Option Nat) : Nat :=
  match memberStateNumber with
  | some m => if 4 < m then m else planNumber.getD 4
  | none => planNumber.getD 4

/-- Art. 6(1): the default number of bicycle places is four. -/
theorem bicyclePlaces_default : bicyclePlacesRequired none none = 4 := rfl

/-- Art. 6(1): counterexample: four places are not an absolute minimum; a plan may fix fewer. -/
theorem bicyclePlaces_plan_below_four : bicyclePlacesRequired (some 2) none = 2 := rfl

/-- Art. 6(1): a Member State number above four always prevails. -/
theorem bicyclePlaces_memberState (plan : Option Nat) (m : Nat) (h : 4 < m) :
    bicyclePlacesRequired plan (some m) = m := by
  simp [bicyclePlacesRequired, h]

/-! ## Art. 7: no waiver -/

/-- Art. 7: contractual terms cannot reduce what the Regulation gives (para. 1) but may give
    more (para. 2). -/
def owedUnderContract (statutory contractual : Nat) : Nat := max statutory contractual

/-- Art. 7(1): contractual terms cannot reduce what the Regulation gives. -/
theorem owedUnderContract_ge (s c : Nat) : s ≤ owedUnderContract s c := Nat.le_max_left s c

/-! ## Art. 15: advance payments -/

/-- Art. 15(2): at least EUR 21 000 per passenger in the event of death. -/
def minAdvanceOnDeath : Nat := 2100000

/-- Art. 15(1): at the latest 15 days after the identity of the person entitled is established. -/
def advancePaymentDeadline (hol : List Date) (identified : Date) : Date :=
  periodEndDate hol identified (.days 15)

/-- Art. 15(2): whether an advance payment meets the minimum. -/
def advanceSufficient (death : Bool) (amount : Nat) : Bool :=
  !death || decide (minAdvanceOnDeath ≤ amount)

/-- Art. 15(3): an advance payment is not a recognition of liability, may be offset against
    later sums, and is returnable only if the damage was caused by the passenger's negligence
    or fault or the recipient was not the person entitled. -/
def advanceReturnable (passengerNegligenceOrFault wrongRecipient : Bool) : Bool :=
  passengerNegligenceOrFault || wrongRecipient

/-- Art. 15(3): what remains to be paid once an advance is offset against a later award. -/
def remainingAfterAdvance (award advance : Nat) : Nat := award - advance

/-! ## Chapter V: persons with disabilities and persons with reduced mobility -/

/-- Art. 11(4): a person with disabilities may buy the ticket on board at no extra cost if the
    station has no ticket office, no accessible ticketing machine and no other accessible way to
    buy in advance, unless the undertaking limits this for security or compulsory reservation.
    A Member State may extend the right to all passengers. -/
def mayBuyOnBoardAtNoExtraCost (disabled extendedToAll ticketOffice accessibleMachine
    otherAccessibleMeans securityOrReservationLimit : Bool) : Bool :=
  (disabled || extendedToAll) && !ticketOffice && !accessibleMachine && !otherAccessibleMeans &&
    !securityOrReservationLimit

/-- Art. 21(2): reservations and tickets at no additional cost. -/
def prmSurcharge : Nat := 0

/-- Art. 23(1)(b): an accompanying person required by the undertaking travels free of charge. -/
def accompanyingPersonFare (requiredByUndertaking : Bool) (normalFare : Nat) : Nat :=
  if requiredByUndertaking then 0 else normalFare

/-- Art. 22(2): the `n`-th working day after day number `start` (Reg 1182/71 Art. 2(2)). -/
def workingDaysAfter (hol : List Date) (start : Nat) : Nat → Nat
  | 0 => start
  | n + 1 => nextWorkingDay hol (workingDaysAfter hol start n + 1)

/-- Art. 22(2): written reasons for a refusal or for requiring an accompanying person, on
    request, within five working days of the refusal. -/
def reasonsDeadline (hol : List Date) (refusal : Date) : Date :=
  Date.ofDays (workingDaysAfter hol refusal.toDays 5)

/-- Helper for Art. 22(2): `n` working days are at least `n` calendar days. -/
theorem workingDaysAfter_ge (hol : List Date) (start n : Nat) :
    start + n ≤ workingDaysAfter hol start n := by
  induction n with
  | zero => simp [workingDaysAfter]
  | succ n ih =>
      have := le_nextWorkingDay hol (workingDaysAfter hol start n + 1)
      simp only [workingDaysAfter]
      omega

/-- Art. 24(a): the standard notification period, in hours. -/
def standardNoticeHours : Nat := 24

/-- Art. 24(a), fourth subparagraph: Member States may extend it up to 36 hours. -/
def maxNoticeHours : Nat := 36

/-- Art. 24(a), fourth subparagraph: the extension may not go beyond 30 June 2026. -/
def noticeExtensionEnd : Date := ⟨2026, 6, 30⟩

/-- Art. 24(a): the notification period that applies to assistance needed on `needed`, in a
    Member State that set `memberStateHours` (24 if it did not extend). -/
def noticeHours (memberStateHours : Nat) (needed : Date) : Nat :=
  if needed ≤ noticeExtensionEnd then max standardNoticeHours (min memberStateHours maxNoticeHours)
  else standardNoticeHours

/-- Art. 24(a): assistance is guaranteed if the need was notified at least the notification
    period before the assistance is needed (`minutesBefore`). -/
def notifiedInTime (memberStateHours : Nat) (needed : Date) (minutesBefore : Nat) : Bool :=
  decide (60 * noticeHours memberStateHours needed ≤ minutesBefore)

/-- Art. 24(a), third subparagraph: the passenger should cancel later journeys of a
    multi-journey notification at least 12 hours in advance. -/
def cancellationNoticeHours : Nat := 12

/-- Art. 24(e): the time before departure at which the person must be at the designated point:
    the stipulated time, at most 60 minutes, or 30 minutes if none is stipulated. -/
def presentationLead (stipulated : Option Nat) : Nat :=
  match stipulated with
  | some s => min s 60
  | none => 30

/-- Art. 23(1) and Art. 24: the level of assistance. -/
inductive AssistanceLevel where
  /-- Assistance must be provided as requested (Art. 23(1)(e), Art. 24(a)). -/
  | guaranteed
  /-- All reasonable efforts (Art. 24(c), Art. 23(1)(g)). -/
  | reasonableEfforts
  deriving DecidableEq, Repr

/-- Art. 23(1)(e) and Art. 24(a), (c), (e): assistance is guaranteed with timely notification,
    timely presentation and trained staff on duty; otherwise the undertaking and station
    manager owe reasonable efforts. -/
def assistanceLevel (memberStateHours : Nat) (needed : Date) (notifiedMinutesBefore : Nat)
    (stipulated : Option Nat) (presentedMinutesBefore : Nat) (trainedStaff : Bool) :
    AssistanceLevel :=
  if notifiedInTime memberStateHours needed notifiedMinutesBefore &&
      decide (presentationLead stipulated ≤ presentedMinutesBefore) && trainedStaff
  then .guaranteed else .reasonableEfforts

/-- Art. 24(a): the notification period is always between 24 and 36 hours. -/
theorem noticeHours_bounds (m : Nat) (d : Date) :
    24 ≤ noticeHours m d ∧ noticeHours m d ≤ 36 := by
  unfold noticeHours standardNoticeHours maxNoticeHours
  split <;> omega

/-- Art. 24(a): after 30 June 2026 the period is 24 hours in every Member State. -/
theorem noticeHours_after_2026 (m : Nat) (d : Date) (h : noticeExtensionEnd < d) :
    noticeHours m d = 24 := by
  have : ¬ d ≤ noticeExtensionEnd := by
    intro h'
    change noticeExtensionEnd.toDays < d.toDays at h
    change d.toDays ≤ noticeExtensionEnd.toDays at h'
    omega
  simp [noticeHours, this, standardNoticeHours]

/-- Art. 24(a): notifying 24 hours ahead is always enough after 30 June 2026. -/
theorem notice_24h_enough_after_2026 (m : Nat) (d : Date) (h : noticeExtensionEnd < d) :
    notifiedInTime m d (24 * 60) = true := by
  simp [notifiedInTime, noticeHours_after_2026 m d h]

/-- Art. 24(e): presenting oneself 60 minutes before departure is always in time. -/
theorem presentationLead_le_60 (s : Option Nat) : presentationLead s ≤ 60 := by
  cases s with
  | none => decide
  | some s => exact Nat.min_le_right s 60

/-- Art. 25(1): compensation for lost or damaged mobility equipment, assistive devices or
    assistance dogs: replacement or repair (or treatment) plus temporary replacement costs if
    the undertaking or station manager did not provide one (para. 2). No ceiling applies. -/
def mobilityEquipmentCompensation (replacementOrRepair temporaryCosts : Nat)
    (temporaryProvided : Bool) : Nat :=
  replacementOrRepair + if temporaryProvided then 0 else temporaryCosts

/-- Art. 25(1): the compensation covers at least the replacement or repair cost. -/
theorem mobilityEquipment_full_cost (r t : Nat) (p : Bool) :
    r ≤ mobilityEquipmentCompensation r t p := by
  unfold mobilityEquipmentCompensation; omega

/-! ## Chapters VI and VII: complaints and enforcement -/

/-- Art. 28(1): station managers of stations handling on average more than 10 000 passengers
    per day over a year must set up a complaint-handling mechanism; every railway undertaking
    must. -/
def mustHandleComplaints (isRailwayUndertaking : Bool) (averageDailyPassengers : Nat) : Bool :=
  isRailwayUndertaking || decide (10000 < averageDailyPassengers)

/-- Art. 28(2): a complaint must be submitted within three months of the incident. -/
def complaintDeadline (hol : List Date) (incident : Date) : Date :=
  periodEndDate hol incident (.months 3)

/-- Art. 28(2): a reasoned reply within one month of receipt. -/
def replyDeadline (hol : List Date) (receipt : Date) : Date :=
  periodEndDate hol receipt (.months 1)

/-- Art. 28(2): in justified cases, the reply may come later but within a period of less than
    three months from receipt. -/
def extendedReplyInTime (receipt reply : Date) : Bool := decide (reply < receipt.addMonths 3)

/-- Art. 33(1): complaint to the national enforcement body (or other designated body) within
    three months of receiving the rejection. -/
def enforcementBodyDeadline (hol : List Date) (rejectionReceived : Date) : Date :=
  periodEndDate hol rejectionReceived (.months 3)

/-- Art. 33(1), second sentence: without a reply within three months of the original complaint,
    the passenger may go to the body. -/
def mayEscalateWithoutReply (hol : List Date) (originalComplaint today : Date) : Bool :=
  decide (periodEnd hol originalComplaint (.months 3) < today.toDays)

/-- Art. 33(3): acknowledgement of receipt within two weeks. -/
def acknowledgementDeadline (hol : List Date) (receipt : Date) : Date :=
  periodEndDate hol receipt (.weeks 2)

/-- Art. 33(3): the procedure takes at most three months from the establishment of the file,
    six in complex cases (cases involving legal proceedings may take longer). -/
def procedureDeadline (hol : List Date) (fileEstablished : Date) (complex : Bool) : Date :=
  periodEndDate hol fileEstablished (.months (if complex then 6 else 3))

/-- Art. 32(2): documents and information to the national enforcement body within one month of
    the request, up to three months in complex cases. -/
def informationDeadline (hol : List Date) (request : Date) (complex : Bool) : Date :=
  periodEndDate hol request (.months (if complex then 3 else 1))

/-- Art. 31(4): enforcement obligations for Cyprus and Malta as regards station and
    infrastructure managers apply only once a railway system exists, and as regards railway
    undertakings only once one has been licensed there. -/
def enforcementObligationsApply (cyprusOrMalta railwaySystem licensedUndertaking : Bool)
    (concernsUndertakings : Bool) : Bool :=
  !cyprusOrMalta || (if concernsUndertakings then licensedUndertaking else railwaySystem)

/-- Art. 33(4) and (5): what the complaint is about. -/
inductive ComplaintSubject where
  /-- An incident involving a railway undertaking. -/
  | railwayUndertaking
  /-- An alleged infringement by a station or infrastructure manager. -/
  | stationOrInfrastructureManager
  deriving DecidableEq, Repr

/-- Art. 33(4) and (5): the Member State whose body handles the complaint: the State that
    licensed the undertaking, or the State where the incident occurred. Under Art. 33(6) the
    bodies may agree on `derogation` in the passenger's interest. -/
def competentState {α : Type} (subject : ComplaintSubject) (licensingState incidentState : α)
    (derogation : Option α := none) : α :=
  match derogation with
  | some s => s
  | none =>
      match subject with
      | .railwayUndertaking => licensingState
      | .stationOrInfrastructureManager => incidentState

/-- Art. 33(4): without derogation, a complaint against an undertaking goes to the licensing
    State, wherever the incident happened. -/
theorem competentState_undertaking {α : Type} (l i : α) :
    competentState .railwayUndertaking l i = l := rfl

/-- Art. 28(1): a station with exactly 10 000 passengers a day needs no mechanism of its own. -/
theorem station_threshold_strict :
    mustHandleComplaints false 10000 = false ∧ mustHandleComplaints false 10001 = true := by
  decide

end EuLaw.Transport.RailPassengers
