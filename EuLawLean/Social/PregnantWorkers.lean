import EuLawLean.Time.Calendar
import EuLawLean.Time.Reg1182_71

/-!
# Pregnant Workers Directive 92/85/EEC

## Legal status at 11 December 2026

* Council Directive 92/85/EEC of 19 October 1992 on the introduction of measures to encourage
  improvements in the safety and health at work of pregnant workers and workers who have
  recently given birth or are breastfeeding (tenth individual Directive within the meaning of
  Article 16(1) of Directive 89/391/EEC), OJ L 348, 28.11.1992, p. 1,
  ELI <http://data.europa.eu/eli/dir/1992/85/oj>.
* Text used: the consolidated version 01992L0085-20190726 retrieved from CELLAR. It
  incorporates the three amendments of the Directive:
  * Directive 2007/30/EC (OJ L 165, 27.6.2007, p. 21), whose Art. 3 repealed Art. 14(4), (5)
    and (6) (implementation reports) with effect from 27 June 2007; its Art. 1 inserted in
    Directive 89/391/EEC an Art. 17a on a single five-yearly report covering the individual
    Directives;
  * Directive 2014/27/EU (OJ L 65, 5.3.2014, p. 1), which aligned Annex I, points A.2, A.3(a)
    and (b) and B, with Directive 2000/54/EC, the CLP Regulation 1272/2008 and Directive
    2004/37/EC;
  * Regulation (EU) 2019/1243 (OJ L 198, 25.7.2019, p. 241), which replaced Art. 13 by the
    delegation of power to amend Annex I (Arts. 13, 13a and 13b).

## As modelled

* Art. 1(3): non-regression against the level of protection on 19 October 1992.
* Art. 2: the three categories of protected worker; each requires that the worker inform her
  employer of her condition.
* Art. 4 with Annex I: the risk assessment for activities liable to involve a specific risk of
  exposure to a listed agent, process or working condition (including the CLP hazard statements
  of Annex I, point A.3(a)), and who must be informed of its results (Art. 4(2)).
* Art. 5: the cascade adjustment, then another job, then leave, and Art. 5(4).
* Art. 6 with Annex II: duties a pregnant (Section A) or breastfeeding (Section B) worker may
  under no circumstances be obliged to perform.
* Art. 7: night work, with the medical certificate and the alternatives of Art. 7(2).
* Art. 8: maternity leave of at least 14 continuous weeks, including at least 2 compulsory
  weeks, allocated before and/or after confinement.
* Art. 9: time off without loss of pay for ante-natal examinations.
* Art. 10: the prohibition of dismissal from the beginning of pregnancy to the end of maternity
  leave, the exception, the authority's consent, written grounds, and the case law of the Court
  of Justice in Case C-460/06 Paquay (preparatory steps) and Case C-103/16 Porras Guisado
  (collective redundancies, grounds, preventive protection).
* Art. 11: employment rights, the adequate allowance at least at the sick-pay level subject to
  a national ceiling (Art. 11(3)), and the qualifying period of at most 12 months (Art. 11(4)).
* Arts. 13 and 13a: the delegation of power to amend Annex I, its five-year periods, the report
  and opposition deadlines, and the objection period (with Art. 13b, urgency procedure).
* Art. 14(1): transposition by 19 October 1994.

Not modelled: Art. 3 (Commission guidelines), Art. 12 (defence of rights), Art. 14(2) and (3)
(reference and communication), Art. 15 (addressees); the general framework of Directive
89/391/EEC that Art. 1(2) makes applicable.

## Assumptions

* Art. 2: whether a worker is pregnant, has recently given birth or is breastfeeding "within the
  meaning of national legislation and/or national practice", and whether she has informed her
  employer "in accordance with" it, are inputs. A worker who has not informed her employer is
  outside Art. 2 and so outside Arts. 4(1) to 11 (but other instruments, such as Directive
  2006/54/EC, may still protect her; they are not modelled). In Porras Guisado (paras. 277 to
  285) the Court did not decide the point, so this is the literal reading of Art. 2.
* Arts. 4 and 6: Annexes I and II are "non-exhaustive". An agent not listed in Annex I still
  triggers the Art. 4(1) assessment when the activity is liable to involve a specific risk of
  exposure to it (an input). Art. 6 is read as biting only on the agents and conditions listed
  in Annex II; other risks are governed by Art. 5. Because Art. 6 refers to "the assessment",
  Annex II items also trigger the Art. 4(1) assessment.
* Annex I qualifiers ("in so far as it is known that they endanger the health of pregnant women
  and the unborn child", "regarded as agents causing foetal lesions") and the Annex II provisos
  (adequate protection by immunisation, lead "capable of being absorbed") are inputs.
* Art. 5: "technically and/or objectively feasible" and "can reasonably be required on duly
  substantiated grounds" are folded into one input per step. The cascade is strict: each step
  is lawful only if the previous step is not available.
* Art. 7(1): the national authority sets the length of the period after childbirth; whether the
  worker is within it is an input.
* Art. 8: leave is counted in whole weeks. "Continuous" excludes splitting the 14 weeks.
  Nothing requires any of the leave to fall before confinement. The compulsory weeks are part of
  the 14 weeks, not added to them.
* Art. 10: the protected period ends with the maternity leave the worker actually takes under
  national law implementing Art. 8(1) (an input date), which may be longer than 14 weeks; both
  ends of the period are included. Art. 10(1) and (2) are separate duties: a dismissal outside
  the exception is unlawful under point 1, and one within it still breaches point 2 if written,
  duly substantiated grounds are not given. "Permitted under national legislation and/or
  practice" and "not connected with their condition" are inputs.
* Art. 11(3): the allowance is "deemed adequate if" it reaches the sick-pay benchmark. Following
  the statement of the Council and the Commission entered in the minutes of 19 October 1992,
  which calls that reference a "minimum amount", the benchmark is read as a floor: an allowance
  below it is treated as inadequate. A national ceiling lowers the benchmark to the ceiling.
  The sick-pay benchmark applies only to the Art. 11(2)(b) allowance during maternity leave,
  not to Art. 11(1).
* Art. 11(4): the qualifying period is counted in whole months of previous employment
  immediately before the presumed date of confinement.
* Amounts are in euro cents per week.
-/

namespace EuLaw.Social.PregnantWorkers

open EuLaw.Time

/-! ## Art. 1(3): non-regression -/

/-- The date of adoption of the Directive, the reference date of Art. 1(3) and Art. 14(1). -/
def adoptionDate : Date := ⟨1992, 10, 19⟩

/-- Art. 1(3): the Directive may not reduce the level of protection that existed in a Member
    State on its date of adoption. Levels are on one ordinal scale. -/
def nonRegression (levelAtAdoption levelNow : Nat) : Bool := levelAtAdoption ≤ levelNow

/-! ## Art. 2: definitions -/

/-- Art. 2: a worker, her condition and whether she has informed her employer of it. -/
structure Worker where
  /-- Pregnant. -/
  pregnant : Bool := false
  /-- Has recently given birth, within the meaning of national law or practice. -/
  recentlyGaveBirth : Bool := false
  /-- Breastfeeding, within the meaning of national law or practice. -/
  breastfeeding : Bool := false
  /-- Has informed her employer of her condition, in accordance with national law or
      practice. -/
  informedEmployer : Bool := false
  deriving DecidableEq, Repr

namespace Worker

/-- Art. 2(a): pregnant worker. -/
def isPregnantWorker (w : Worker) : Bool := w.pregnant && w.informedEmployer

/-- Art. 2(b): worker who has recently given birth. -/
def isRecentlyGaveBirthWorker (w : Worker) : Bool := w.recentlyGaveBirth && w.informedEmployer

/-- Art. 2(c): worker who is breastfeeding. -/
def isBreastfeedingWorker (w : Worker) : Bool := w.breastfeeding && w.informedEmployer

/-- A worker "within the meaning of Art. 2". -/
def withinArt2 (w : Worker) : Bool :=
  w.isPregnantWorker || w.isRecentlyGaveBirthWorker || w.isBreastfeedingWorker

/-- Art. 2: every protected category requires that the worker inform her employer. -/
theorem informed_of_withinArt2 {w : Worker} (h : w.withinArt2 = true) :
    w.informedEmployer = true := by
  cases w with
  | mk p r b i => cases p <;> cases r <;> cases b <;> cases i <;> simp_all [withinArt2,
      isPregnantWorker, isRecentlyGaveBirthWorker, isBreastfeedingWorker]

/-- Counterexample to "every pregnant worker is protected": a pregnant worker who has not
    informed her employer is outside Art. 2. -/
theorem uninformed_not_withinArt2 : ({ pregnant := true } : Worker).withinArt2 = false := by
  decide

end Worker

/-! ## Art. 4 and Annex I: assessment and information -/

/-- The agents, processes and working conditions of Annexes I and II. -/
inductive Hazard where
  /-- Annex I, A.1(a): shocks, vibration or movement. -/
  | shocksVibration
  /-- Annex I, A.1(b): handling of loads entailing risks, particularly dorsolumbar. -/
  | loadHandling
  /-- Annex I, A.1(c): noise. -/
  | noise
  /-- Annex I, A.1(d): ionizing radiation. -/
  | ionizingRadiation
  /-- Annex I, A.1(e): non-ionizing radiation. -/
  | nonIonizingRadiation
  /-- Annex I, A.1(f): extremes of cold or heat. -/
  | extremeTemperature
  /-- Annex I, A.1(g): movements and postures, travelling, mental and physical fatigue. -/
  | posturesFatigue
  /-- Annex II, A.1(a): work in hyperbaric atmosphere, e.g. underwater diving. -/
  | hyperbaric
  /-- Annex I, A.2: biological agent of the given risk group of Directive 2000/54/EC. -/
  | biological (riskGroup : Nat)
  /-- Annex II, A.1(b): toxoplasma. -/
  | toxoplasma
  /-- Annex II, A.1(b): rubella virus. -/
  | rubella
  /-- Annex I, A.3(a): a substance or mixture classified under Regulation 1272/2008 with the
      given hazard statement. -/
  | clpSubstance (hazardStatement : String)
  /-- Annex I, A.3(b): chemical agents in Annex I to Directive 2004/37/EC. -/
  | carcinogenDirectiveAgent
  /-- Annex I, A.3(c): mercury and mercury derivatives. -/
  | mercury
  /-- Annex I, A.3(d): antimitotic drugs. -/
  | antimitoticDrugs
  /-- Annex I, A.3(e): carbon monoxide. -/
  | carbonMonoxide
  /-- Annex I, A.3(f): chemical agents of known and dangerous percutaneous absorption. -/
  | percutaneousAgent
  /-- Annex II, A.1(c) and B.1(a): lead and lead derivatives. -/
  | lead
  /-- Annex I, B: industrial processes listed in Annex I to Directive 2004/37/EC. -/
  | carcinogenProcess
  /-- Annex I, C, Annex II, A.2 and B.2: underground mining work. -/
  | undergroundMining
  /-- Anything not listed. -/
  | unlisted
  deriving DecidableEq, Repr

/-- Annex I, A.3(a), as substituted by Directive 2014/27/EU: the hazard statements for germ
    cell mutagenicity, carcinogenicity, reproductive toxicity (including effects on or via
    lactation) and specific target organ toxicity after single exposure. -/
def annexIHazardStatements : List String :=
  ["H340", "H341", "H350", "H350i", "H351", "H360", "H360D", "H360FD", "H360Fd", "H360Df",
   "H361", "H361d", "H361fd", "H362", "H370", "H371"]

/-- Annex I (referred to in Art. 4(1)): whether a hazard is listed. Biological agents count for
    risk groups 2, 3 and 4 only. -/
def Hazard.inAnnexI : Hazard → Bool
  | .shocksVibration | .loadHandling | .noise | .ionizingRadiation | .nonIonizingRadiation
  | .extremeTemperature | .posturesFatigue => true
  | .biological g => 2 ≤ g && g ≤ 4
  | .clpSubstance h => annexIHazardStatements.contains h
  | .carcinogenDirectiveAgent | .mercury | .antimitoticDrugs | .carbonMonoxide
  | .percutaneousAgent | .carcinogenProcess | .undergroundMining => true
  | _ => false

/-- Annex II, Section A (pregnant workers, Art. 6(1)). `immunised` is the proviso for toxoplasma
    and rubella; `absorbable` the proviso for lead. -/
def Hazard.inAnnexIIA (h : Hazard) (immunised absorbable : Bool) : Bool :=
  match h with
  | .hyperbaric => true
  | .toxoplasma | .rubella => !immunised
  | .lead => absorbable
  | .undergroundMining => true
  | _ => false

/-- Annex II, Section B (breastfeeding workers, Art. 6(2)). -/
def Hazard.inAnnexIIB (h : Hazard) (absorbable : Bool) : Bool :=
  match h with
  | .lead => absorbable
  | .undergroundMining => true
  | _ => false

/-- Art. 4(1) and Annex I: an activity of the undertaking and the risk it involves. -/
structure Activity where
  /-- The hazard concerned. -/
  hazard : Hazard
  /-- The activity is liable to involve a specific risk of exposure to it. -/
  specificRisk : Bool
  /-- For an unlisted hazard: it is comparable to the listed ones (the lists are
      non-exhaustive). -/
  comparableUnlisted : Bool := false
  deriving DecidableEq, Repr

/-- Art. 4(1): the employer must assess the nature, degree and duration of exposure. Annex I is
    non-exhaustive; Annex II items also call for the assessment Art. 6 refers to. -/
def assessmentRequired (a : Activity) : Bool :=
  a.specificRisk &&
    (a.hazard.inAnnexI || a.hazard.inAnnexIIA false true || a.hazard.inAnnexIIB true ||
      a.comparableUnlisted)

/-- Art. 4(2): the results of the assessment and the measures must be communicated to workers
    within Art. 2 and to workers likely to be in one of those situations (and/or their
    representatives). -/
def mustBeInformed (w : Worker) (likelyToBeInArt2Situation : Bool) : Bool :=
  w.withinArt2 || likelyToBeInArt2Situation

/-- Art. 4(2): a worker who is not (yet) within Art. 2 must still be informed when she is
    likely to be in one of its situations, for instance a woman of child-bearing age. -/
theorem informed_without_notice (w : Worker) : mustBeInformed w true = true := by
  simp [mustBeInformed]

/-- Annex I, A.2: a risk group 1 biological agent is not listed. -/
theorem riskGroup1_not_listed : (Hazard.biological 1).inAnnexI = false := by decide

/-! ## Art. 5: action further to the assessment -/

/-- Art. 5: the outcome of the Art. 4(1) assessment for one worker. -/
structure Assessment where
  /-- Art. 5(1): the assessment reveals a risk to safety or health, or an effect on the
      pregnancy or breastfeeding. -/
  riskRevealed : Bool
  /-- Art. 5(2): adjusting working conditions and/or hours is technically and/or objectively
      feasible and can reasonably be required. -/
  adjustmentFeasible : Bool
  /-- Art. 5(3): moving her to another job is feasible and can reasonably be required. -/
  moveFeasible : Bool
  deriving DecidableEq, Repr

/-- The measures of Art. 5. -/
inductive Measure where
  /-- No measure required (no risk revealed). -/
  | none
  /-- Art. 5(1): temporary adjustment of working conditions and/or hours. -/
  | adjust
  /-- Art. 5(2): move to another job. -/
  | moveJob
  /-- Art. 5(3): leave for the whole period necessary to protect her safety or health. -/
  | leave
  deriving DecidableEq, Repr

/-- Art. 5(1) to (3): the measure the employer must take. -/
def requiredMeasure (a : Assessment) : Measure :=
  if !a.riskRevealed then .none
  else if a.adjustmentFeasible then .adjust
  else if a.moveFeasible then .moveJob
  else .leave

/-- Art. 5 applies to workers within Art. 2. By Art. 5(4) this includes a worker already
    pursuing an activity forbidden under Art. 6 who becomes pregnant or starts breastfeeding
    and informs her employer: she is then within Art. 2. -/
def art5Applies (w : Worker) : Bool := w.withinArt2

/-- Art. 5: whether the measure taken complies. Where no risk is revealed Art. 5 requires
    nothing, and a voluntary adjustment is not a breach. -/
def compliesArt5 (w : Worker) (a : Assessment) (taken : Measure) : Bool :=
  !art5Applies w || !a.riskRevealed || taken == requiredMeasure a

/-- Art. 5(1) to (3): once a risk is revealed, some measure is always required. -/
theorem measure_of_risk {a : Assessment} (h : a.riskRevealed = true) :
    requiredMeasure a ≠ .none := by
  unfold requiredMeasure
  by_cases h1 : a.adjustmentFeasible = true <;> by_cases h2 : a.moveFeasible = true <;>
    simp [h, h1, h2]

/-- Art. 5(3): leave is required only if neither adjustment nor another job is feasible. -/
theorem leave_last_resort {a : Assessment} (h : requiredMeasure a = .leave) :
    a.riskRevealed = true ∧ a.adjustmentFeasible = false ∧ a.moveFeasible = false := by
  unfold requiredMeasure at h
  cases hr : a.riskRevealed <;> cases ha : a.adjustmentFeasible <;>
    cases hm : a.moveFeasible <;> simp_all

/-- Counterexample to "the employer may simply send her on leave": where adjustment is
    feasible, leave does not comply with Art. 5. -/
theorem leave_not_first :
    compliesArt5 { pregnant := true, informedEmployer := true } ⟨true, true, true⟩ .leave
      = false := by decide

/-! ## Art. 6 and Annex II: cases in which exposure is prohibited -/

/-- Art. 6 and Annex II: a duty the worker may be asked to perform. -/
structure Duty where
  /-- The hazard. -/
  hazard : Hazard
  /-- The assessment has revealed a risk of exposure to it which would jeopardise safety or
      health. -/
  riskJeopardising : Bool
  /-- Annex II, A.1(b): the worker is proved adequately protected by immunisation. -/
  immunised : Bool := false
  /-- Annex II, A.1(c) and B.1(a): the lead is capable of being absorbed. -/
  absorbable : Bool := true
  deriving DecidableEq, Repr

/-- Art. 6(1) and (2): the worker may under no circumstances be obliged to perform the duty. -/
def mayNotBeObliged (w : Worker) (d : Duty) : Bool :=
  d.riskJeopardising &&
    ((w.isPregnantWorker && d.hazard.inAnnexIIA d.immunised d.absorbable) ||
      (w.isBreastfeedingWorker && d.hazard.inAnnexIIB d.absorbable))

/-- Art. 6(1), Annex II, A.2: an informed pregnant worker for whom the assessment reveals a
    jeopardising risk is never obliged to work underground. -/
theorem no_underground_pregnant (w : Worker) (hw : w.isPregnantWorker = true) :
    mayNotBeObliged w ⟨.undergroundMining, true, false, true⟩ = true := by
  simp [mayNotBeObliged, hw, Hazard.inAnnexIIA]

/-- Art. 6(2), Annex II, B: the same for a breastfeeding worker. -/
theorem no_underground_breastfeeding (w : Worker) (hw : w.isBreastfeedingWorker = true) :
    mayNotBeObliged w ⟨.undergroundMining, true, false, true⟩ = true := by
  simp [mayNotBeObliged, hw, Hazard.inAnnexIIB]

/-- Counterexample: Art. 6 does not cover workers who have recently given birth and are not
    breastfeeding (Art. 2(b)); they are protected only by Art. 5. -/
theorem art6_not_recentBirth :
    mayNotBeObliged { recentlyGaveBirth := true, informedEmployer := true }
      ⟨.undergroundMining, true, false, true⟩ = false := by decide

/-- Art. 6(1) and (2), Annex II: counterexample: hyperbaric work is prohibited for pregnant workers (Section A) but not for
    breastfeeding workers (Section B). -/
theorem hyperbaric_breastfeeding :
    mayNotBeObliged { breastfeeding := true, informedEmployer := true }
      ⟨.hyperbaric, true, false, true⟩ = false := by decide

/-- Art. 6(1), Annex II, A.2: counterexample: rubella exposure is not prohibited for a pregnant worker proved
    adequately protected by immunisation. -/
theorem rubella_immunised :
    mayNotBeObliged { pregnant := true, informedEmployer := true }
      ⟨.rubella, true, true, true⟩ = false := by decide

/-- Art. 6 bites only where the assessment revealed a jeopardising risk. -/
theorem art6_needs_assessment (w : Worker) (d : Duty) (h : d.riskJeopardising = false) :
    mayNotBeObliged w d = false := by
  simp [mayNotBeObliged, h]

/-! ## Art. 7: night work -/

/-- Art. 7: a request to perform night work. -/
structure NightWork where
  /-- The worker is pregnant. -/
  duringPregnancy : Bool
  /-- The worker is within the period after childbirth set by the national authority. -/
  withinPostBirthPeriod : Bool
  /-- A medical certificate states that this is necessary for her safety or health. -/
  medicalCertificate : Bool
  /-- Art. 7(2)(a): transfer to daytime work is feasible and can reasonably be required. -/
  daytimeTransferFeasible : Bool
  deriving DecidableEq, Repr

/-- The outcomes of Art. 7. -/
inductive NightOutcome where
  /-- Art. 7 does not apply: night work may be required under the general rules. -/
  | mayBeObliged
  /-- Art. 7(2)(a): transfer to daytime work. -/
  | daytimeWork
  /-- Art. 7(2)(b): leave from work or extension of maternity leave. -/
  | leaveOrExtension
  deriving DecidableEq, Repr

/-- Art. 7(1) and (2). -/
def nightOutcome (w : Worker) (n : NightWork) : NightOutcome :=
  if w.withinArt2 && (n.duringPregnancy || n.withinPostBirthPeriod) && n.medicalCertificate then
    if n.daytimeTransferFeasible then .daytimeWork else .leaveOrExtension
  else .mayBeObliged

/-- Counterexample to "pregnant workers never work nights": without a medical certificate,
    Art. 7 does not protect her. -/
theorem night_needs_certificate :
    nightOutcome { pregnant := true, informedEmployer := true } ⟨true, false, false, true⟩
      = .mayBeObliged := by decide

/-- Art. 7(2): with a certificate, a protected worker is never obliged to work nights. -/
theorem night_protected (w : Worker) (n : NightWork) (hw : w.withinArt2 = true)
    (hp : n.duringPregnancy = true) (hc : n.medicalCertificate = true) :
    nightOutcome w n ≠ .mayBeObliged := by
  unfold nightOutcome
  by_cases hd : n.daytimeTransferFeasible = true <;> simp [hw, hp, hc, hd]

/-! ## Art. 8: maternity leave -/

/-- Art. 8: a national maternity leave regime, in weeks. -/
structure LeaveRegime where
  /-- Weeks of leave allocated before confinement. -/
  weeksBefore : Nat
  /-- Weeks of leave allocated after confinement. -/
  weeksAfter : Nat
  /-- The leave forms one continuous period. -/
  continuous : Bool
  /-- Compulsory weeks before confinement (part of `weeksBefore`). -/
  compulsoryBefore : Nat
  /-- Compulsory weeks after confinement (part of `weeksAfter`). -/
  compulsoryAfter : Nat
  deriving DecidableEq, Repr

namespace LeaveRegime

/-- Helper for Art. 8(1): total weeks of leave. -/
def total (r : LeaveRegime) : Nat := r.weeksBefore + r.weeksAfter

/-- Helper for Art. 8(2): total compulsory weeks. -/
def compulsory (r : LeaveRegime) : Nat := r.compulsoryBefore + r.compulsoryAfter

/-- Art. 8(1) and (2): a continuous period of at least 14 weeks, before and/or after
    confinement, including at least 2 compulsory weeks. -/
def complies (r : LeaveRegime) : Bool :=
  r.continuous && 14 ≤ r.total && 2 ≤ r.compulsory &&
    r.compulsoryBefore ≤ r.weeksBefore && r.compulsoryAfter ≤ r.weeksAfter

/-- Art. 8: every compliant regime gives at least 14 continuous weeks, of which at least 2 are
    compulsory and the compulsory weeks are within the leave. -/
theorem complies_bounds {r : LeaveRegime} (h : r.complies = true) :
    r.continuous = true ∧ 14 ≤ r.total ∧ 2 ≤ r.compulsory ∧ r.compulsory ≤ r.total := by
  simp only [complies, Bool.and_eq_true, decide_eq_true_iff] at h
  obtain ⟨⟨⟨⟨hc, h14⟩, h2⟩, hb⟩, ha⟩ := h
  refine ⟨hc, h14, h2, ?_⟩
  simp only [compulsory, total]
  omega

/-- Art. 8(1) and (2): counterexample to "leave must start before confinement": 14 weeks all after confinement,
    2 of them compulsory, comply. -/
theorem allAfter_complies : complies ⟨0, 14, true, 0, 2⟩ = true := by decide

/-- Art. 8(1): counterexample: 14 weeks split into two blocks do not comply (not continuous). -/
theorem split_fails : complies ⟨6, 8, false, 0, 2⟩ = false := by decide

/-- Art. 8(2): counterexample: 20 weeks with no compulsory part do not comply. -/
theorem noCompulsory_fails : complies ⟨6, 14, true, 0, 0⟩ = false := by decide

/-- Art. 8(1) and (2): counterexample: 12 weeks plus 2 compulsory weeks counted on top do not make 14; the
    compulsory weeks are inside the leave. -/
theorem compulsory_not_on_top : complies ⟨0, 12, true, 0, 2⟩ = false := by decide

/-- Art. 8: lengthening a compliant regime after confinement keeps it compliant. -/
theorem complies_extend {r : LeaveRegime} (h : r.complies = true) (k : Nat) :
    complies { r with weeksAfter := r.weeksAfter + k } = true := by
  obtain ⟨wb, wa, c, cb, ca⟩ := r
  simp only [complies, total, compulsory, Bool.and_eq_true, decide_eq_true_iff] at h ⊢
  obtain ⟨⟨⟨⟨hc, h14⟩, h2⟩, hb⟩, ha⟩ := h
  have h14' := of_decide_eq_true h14
  exact ⟨⟨⟨⟨hc, decide_eq_true (by omega)⟩, h2⟩, hb⟩, by omega⟩

end LeaveRegime

/-! ## Art. 9: ante-natal examinations -/

/-- Art. 9: a pregnant worker within Art. 2(a) must get time off without loss of pay where the
    examination has to take place during working hours. `payLost` is in cents. -/
def compliesArt9 (w : Worker) (duringWorkingHours timeOffGranted : Bool) (payLost : Nat) :
    Bool :=
  !(w.isPregnantWorker && duringWorkingHours) || (timeOffGranted && payLost == 0)

/-- Art. 9: any loss of pay for a required examination in working hours breaches it. -/
theorem art9_no_pay_loss (w : Worker) (hw : w.isPregnantWorker = true) (n : Nat)
    (hn : 0 < n) : compliesArt9 w true true n = false := by
  have : (n == 0) = false := by
    cases n with
    | zero => omega
    | succ _ => rfl
  simp [compliesArt9, hw, this]

/-- Counterexample: Art. 9 gives nothing for an examination that can be held outside working
    hours. -/
theorem art9_outside_hours :
    compliesArt9 { pregnant := true, informedEmployer := true } false false 5000 = true := by
  decide

/-! ## Art. 10: prohibition of dismissal -/

/-- A dismissal, with the facts relevant under Art. 10. -/
structure Dismissal where
  /-- The worker at the time of dismissal. -/
  worker : Worker
  /-- Beginning of the pregnancy. -/
  pregnancyStart : Date
  /-- End of the maternity leave referred to in Art. 8(1). -/
  leaveEnd : Date
  /-- Date of the first preparatory step for the decision (Paquay). -/
  preparatoryStep : Date
  /-- Date the dismissal is notified. -/
  notification : Date
  /-- The dismissal is connected with her condition (pregnancy, birth, breastfeeding). -/
  connectedWithCondition : Bool
  /-- An exceptional case permitted under national law or practice (for example a collective
      redundancy, Porras Guisado, point 1 of the operative part). -/
  exceptionalCase : Bool
  /-- National law requires the consent of the competent authority. -/
  consentRequired : Bool := false
  /-- The competent authority has consented. -/
  consentGiven : Bool := false
  /-- Art. 10(2): duly substantiated grounds were cited in writing. -/
  writtenGrounds : Bool
  deriving DecidableEq, Repr

namespace Dismissal

/-- Art. 10(1): a date in the protected period, from the beginning of pregnancy to the end of
    maternity leave, both included. -/
def inPeriod (x : Dismissal) (d : Date) : Bool :=
  x.pregnancyStart.toDays ≤ d.toDays && d.toDays ≤ x.leaveEnd.toDays

/-- Art. 10(1) as read in Paquay (C-460/06, point 1 of the operative part): the prohibition
    covers notification during the period and, for a decision on grounds of her condition, the
    taking of preparatory steps before the end of the period. -/
def caught (x : Dismissal) : Bool :=
  x.inPeriod x.notification ||
    (x.connectedWithCondition && x.preparatoryStep.toDays ≤ x.leaveEnd.toDays)

/-- Art. 10(1): the exception: an exceptional case, not connected with her condition, permitted
    under national law, with the competent authority's consent where applicable. -/
def exceptionApplies (x : Dismissal) : Bool :=
  x.exceptionalCase && !x.connectedWithCondition && (!x.consentRequired || x.consentGiven)

/-- Art. 10(1): the dismissal is not prohibited. -/
def lawfulArt10_1 (x : Dismissal) : Bool :=
  !(x.worker.withinArt2 && x.caught) || x.exceptionApplies

/-- Art. 10(2): a dismissal during the period needs duly substantiated written grounds. -/
def groundsOk (x : Dismissal) : Bool :=
  !(x.worker.withinArt2 && x.inPeriod x.notification) || x.writtenGrounds

/-- Art. 10(1) and (2) together. -/
def compliesArt10 (x : Dismissal) : Bool := x.lawfulArt10_1 && x.groundsOk

/-- Art. 10(1): dismissing a worker within Art. 2 during the protected period without an
    exceptional ground is never lawful. -/
theorem unlawful_without_exception (x : Dismissal) (hw : x.worker.withinArt2 = true)
    (hp : x.inPeriod x.notification = true) (he : x.exceptionalCase = false) :
    x.lawfulArt10_1 = false ∧ x.compliesArt10 = false := by
  simp [compliesArt10, lawfulArt10_1, caught, exceptionApplies, hw, hp, he]

/-- Art. 10(1): a dismissal connected with her condition is never lawful when caught, whatever
    the national exceptions. -/
theorem unlawful_if_connected (x : Dismissal) (hw : x.worker.withinArt2 = true)
    (hc : x.caught = true) (hcon : x.connectedWithCondition = true) :
    x.lawfulArt10_1 = false := by
  simp [lawfulArt10_1, exceptionApplies, hw, hc, hcon]

/-- Paquay: a dismissal on grounds of pregnancy for which preparatory steps were taken before
    the end of the period is prohibited by Art. 10, even though notified after the period has
    ended. -/
theorem paquay (x : Dismissal) (hw : x.worker.withinArt2 = true)
    (hcon : x.connectedWithCondition = true)
    (hprep : x.preparatoryStep.toDays ≤ x.leaveEnd.toDays) :
    x.lawfulArt10_1 = false := by
  apply unlawful_if_connected x hw _ hcon
  simp [caught, hcon, hprep]

/-- Art. 10(2): even a dismissal within the exception breaches the Directive without written
    grounds. -/
theorem grounds_required (x : Dismissal) (hw : x.worker.withinArt2 = true)
    (hp : x.inPeriod x.notification = true) (hg : x.writtenGrounds = false) :
    x.compliesArt10 = false := by
  simp [compliesArt10, groundsOk, hw, hp, hg]

/-- Art. 10(1): where the authority's consent is required and missing, the exception fails. -/
theorem consent_needed (x : Dismissal) (hr : x.consentRequired = true)
    (hg : x.consentGiven = false) : x.exceptionApplies = false := by
  simp [exceptionApplies, hr, hg]

/-- Counterexample: Art. 10 does not protect a worker who has not informed her employer
    (Art. 2), even if she is pregnant. -/
theorem uninformed_unprotected (x : Dismissal) (hi : x.worker.informedEmployer = false) :
    x.lawfulArt10_1 = true := by
  have : x.worker.withinArt2 = false := by
    cases h : x.worker.withinArt2
    · rfl
    · exact absurd (Worker.informed_of_withinArt2 h) (by simp [hi])
  simp [lawfulArt10_1, this]

/-- National implementation of Art. 10(1) and (3). Art. 10(1) requires a preventive
    prohibition: a regime that does not prohibit the dismissal in principle but only declares it
    void after the event does not comply (Porras Guisado, C-103/16, point 3 of the operative
    part). Art. 10(3) separately requires protection from the consequences of a dismissal
    unlawful under point 1 (reparation). -/
def nationalRegimeComplies (preventiveProhibition reparation : Bool) : Bool :=
  preventiveProhibition && reparation

/-- Porras Guisado, point 3: reparation alone is not enough under Art. 10(1). -/
theorem reparation_alone_fails : nationalRegimeComplies false true = false := rfl

/-- Art. 10(2) as read in Porras Guisado (point 2 of the operative part): in a collective
    redundancy the written grounds may be those justifying the collective redundancy, provided
    the objective selection criteria are cited. -/
def collectiveRedundancyGrounds (reasonsInWriting selectionCriteriaCited : Bool) : Bool :=
  reasonsInWriting && selectionCriteriaCited

end Dismissal

/-! ## Art. 11: employment rights and the allowance -/

/-- The situation in which Art. 11 applies. -/
inductive Art11Case where
  /-- Art. 11(1): the cases of Arts. 5, 6 and 7. -/
  | protectiveMeasure
  /-- Art. 11(2): maternity leave under Art. 8. -/
  | maternityLeave
  deriving DecidableEq, Repr

/-- Art. 11(3): the sick-pay benchmark applies only to the Art. 11(2)(b) allowance. -/
def Art11Case.sickPayBenchmarkApplies : Art11Case → Bool
  | .protectiveMeasure => false
  | .maternityLeave => true

/-- A national maternity allowance (Art. 11(2)(b)), amounts in cents per week. -/
structure Allowance where
  /-- The allowance paid. -/
  amount : Nat
  /-- What the worker would receive on a break in her activities on health grounds. -/
  sickPay : Nat
  /-- Any national ceiling. -/
  ceiling : Option Nat := none
  /-- Months of previous employment immediately before the presumed date of confinement
      required for entitlement (Art. 11(4)). -/
  qualifyingMonths : Nat := 0
  deriving DecidableEq, Repr

namespace Allowance

/-- Art. 11(3): the benchmark, subject to the national ceiling. -/
def benchmark (a : Allowance) : Nat :=
  match a.ceiling with
  | none => a.sickPay
  | some c => min a.sickPay c

/-- Art. 11(3): the allowance is adequate. -/
def adequate (a : Allowance) : Bool := a.benchmark ≤ a.amount

/-- Art. 11(4), second subparagraph: no more than 12 months of previous employment. The cap
    applies to the pay or allowance of Art. 11(1) as well as to that of Art. 11(2)(b); the same
    test is used for both. -/
def qualifyingOk (a : Allowance) : Bool := a.qualifyingMonths ≤ 12

/-- Art. 11(2)(b), (3) and (4). -/
def complies (a : Allowance) : Bool := a.adequate && a.qualifyingOk

/-- Art. 11(4): a qualifying period above 12 months never complies, however generous the
    allowance. -/
theorem qualifying_above_12 (a : Allowance) (h : 12 < a.qualifyingMonths) :
    a.complies = false := by
  have : a.qualifyingOk = false := by
    simp only [qualifyingOk, decide_eq_false_iff_not]
    omega
  simp [complies, this]

/-- Art. 11(3): an allowance at least equal to sick pay is always adequate, with or without a
    ceiling. -/
theorem adequate_of_sickPay (a : Allowance) (h : a.sickPay ≤ a.amount) : a.adequate = true := by
  unfold adequate benchmark
  cases a.ceiling with
  | none => simpa using h
  | some c => simp only [decide_eq_true_iff]; exact Nat.le_trans (Nat.min_le_left _ _) h

/-- Art. 11(3): raising the allowance never makes it inadequate. -/
theorem adequate_mono (a : Allowance) (h : a.adequate = true) (k : Nat) :
    ({ a with amount := a.amount + k } : Allowance).adequate = true := by
  obtain ⟨amount, sick, ceil, q⟩ := a
  cases ceil <;> simp only [adequate, benchmark] at h ⊢ <;>
    exact decide_eq_true (by have := of_decide_eq_true h; omega)

/-- Art. 11(3): counterexample to "the allowance must at least equal sick pay": a national ceiling can make
    an allowance below sick pay adequate. -/
theorem ceiling_below_sickPay :
    ({ amount := 60000, sickPay := 80000, ceiling := some 60000 } : Allowance).adequate = true :=
  by decide

/-- Art. 11(2)(b) and (3): counterexample to "maternity pay must equal salary": with sick pay at 70 % of a weekly salary
    of 1 000 euros (100 000 cents), an allowance of 700 euros is adequate. -/
theorem below_salary_adequate :
    ({ amount := 70000, sickPay := 70000 } : Allowance).adequate = true := by decide

end Allowance

/-! ## Arts. 13, 13a and 13b: delegated acts amending Annex I -/

/-- Art. 13a(2): start of the delegation, 26 July 2019. -/
def delegationStart : Date := ⟨2019, 7, 26⟩

/-- Art. 13a(2): end of the `k`-th five-year period (`k = 0` for the first), tacitly extended
    for periods of identical duration. -/
def delegationPeriodEnd (k : Nat) : Date := delegationStart.addMonths (60 * (k + 1))

/-- Art. 13a(2): the Commission's report, not later than nine months before the end of the
    period. -/
def reportDeadline (k : Nat) : Date := delegationStart.addMonths (60 * (k + 1) - 9)

/-- Art. 13a(2): opposition to the extension, not later than three months before the end of the
    period. -/
def oppositionDeadline (k : Nat) : Date := delegationStart.addMonths (60 * (k + 1) - 3)

/-- Art. 13a(6): the objection period, two months from notification, extended by two months at
    the initiative of the Parliament or the Council; computed under Regulation 1182/71. -/
def objectionPeriodEnd (hol : List Date) (notification : Date) (extended : Bool) : Date :=
  Reg1182_71.periodEndDate hol notification (.months (if extended then 4 else 2))

/-- Arts. 13a(6) and 13b(1): a delegated act enters into force without delay under the urgency
    procedure; otherwise only once the objection period has expired without objection, or
    earlier if both institutions have informed the Commission that they will not object.
    Returns whether it is in force on day `today`. -/
def delegatedActInForce (hol : List Date) (notification today : Date) (urgency extended
    objected bothWaived : Bool) : Bool :=
  if urgency then !objected
  else !objected &&
    (bothWaived || (objectionPeriodEnd hol notification extended).toDays < today.toDays)

/-! ## Art. 14: transposition -/

/-- Art. 14(1): transposition not later than two years after adoption: 19 October 1994. -/
def transpositionDeadline : Date := adoptionDate.addMonths 24

end EuLaw.Social.PregnantWorkers
