import EuLawLean.Social.PregnantWorkers

/-!
# Tests: Pregnant Workers Directive 92/85/EEC

Invented situations: a laboratory technician, a nurse on night shifts, a mining engineer, a
diver, national leave and allowance schemes, and dismissals; the facts of Paquay (C-460/06,
paras. 17 to 22) with an assumed start of pregnancy, and a collective redundancy following the
operative part of Porras Guisado (C-103/16). Amounts in
euro cents per week.
-/

namespace EuLaw.Social.PregnantWorkersTests

open EuLaw.Time EuLaw.Social.PregnantWorkers

/-! ## Art. 2 -/

/-- A pregnant laboratory technician who has told her employer. -/
def technician : Worker := { pregnant := true, informedEmployer := true }

/-- The same technician before she has told anyone. -/
def technicianSilent : Worker := { pregnant := true }

/-- A mother back at work and breastfeeding, who has informed her employer. -/
def nursingMother : Worker :=
  { recentlyGaveBirth := true, breastfeeding := true, informedEmployer := true }

/-- A mother back at work who has recently given birth but does not breastfeed. -/
def bottleFeedingMother : Worker := { recentlyGaveBirth := true, informedEmployer := true }

#guard technician.withinArt2
#guard !technicianSilent.withinArt2
#guard nursingMother.isBreastfeedingWorker
#guard bottleFeedingMother.withinArt2 && !bottleFeedingMother.isBreastfeedingWorker

/-- Art. 1(3): lowering the national level of protection below the 1992 level is excluded. -/
example : nonRegression 3 2 = false := by decide

/-! ## Art. 4 and Annex I -/

/- Handling solvents classified H360D (reproductive toxicity) calls for an assessment. -/
#guard assessmentRequired ⟨.clpSubstance "H360D", true, false⟩
/- A substance classified only as a skin irritant (H315) is not listed in Annex I. -/
#guard !(Hazard.clpSubstance "H315").inAnnexI
/- Work with a risk group 3 biological agent (Annex I, A.2). -/
#guard (Hazard.biological 3).inAnnexI
/- An unlisted but comparable risk (the lists are non-exhaustive). -/
#guard assessmentRequired ⟨.unlisted, true, true⟩
#guard !assessmentRequired ⟨.unlisted, true, false⟩
/- No specific risk of exposure: no assessment duty for that activity. -/
#guard !assessmentRequired ⟨.noise, false, false⟩
/- Art. 4(2): a colleague likely to become pregnant is informed of the results. -/
#guard mustBeInformed {} true
#guard !mustBeInformed {} false

/-! ## Art. 5 -/

/- The technician can be given work without solvents: adjustment. -/
#guard requiredMeasure ⟨true, true, true⟩ == .adjust
/- No adjustment possible, another job in the same lab is: move. -/
#guard requiredMeasure ⟨true, false, true⟩ == .moveJob
/- Neither: leave for the whole period necessary. -/
#guard requiredMeasure ⟨true, false, false⟩ == .leave
#guard requiredMeasure ⟨false, false, false⟩ == .none
/- No risk revealed: a voluntary adjustment is not a breach. -/
#guard compliesArt5 technician ⟨false, true, true⟩ .adjust
#guard compliesArt5 technician ⟨true, false, true⟩ .moveJob
#guard !compliesArt5 technician ⟨true, false, true⟩ .leave
/- Art. 5 does not yet apply while she has not informed the employer. -/
#guard compliesArt5 technicianSilent ⟨true, true, true⟩ .none

/-! ## Art. 6 and Annex II -/

/-- A pregnant diver: hyperbaric work, risk revealed. -/
def dive : Duty := ⟨.hyperbaric, true, false, true⟩
#guard mayNotBeObliged technician dive
#guard !mayNotBeObliged nursingMother dive

/-- Lead smelting, lead capable of being absorbed. -/
def smelting : Duty := ⟨.lead, true, false, true⟩
#guard mayNotBeObliged technician smelting
#guard mayNotBeObliged nursingMother smelting
#guard !mayNotBeObliged bottleFeedingMother smelting

/- A paediatric nurse immunised against rubella may be obliged to work on the ward. -/
#guard !mayNotBeObliged technician ⟨.rubella, true, true, true⟩
#guard mayNotBeObliged technician ⟨.rubella, true, false, true⟩
/- Toxoplasma, no immunisation. -/
#guard mayNotBeObliged technician ⟨.toxoplasma, true, false, true⟩

/-! ## Art. 7 -/

/-- A pregnant nurse on night shifts, with a certificate, daytime work available. -/
def nightNurse : NightWork := ⟨true, false, true, true⟩
#guard nightOutcome technician nightNurse == .daytimeWork
#guard nightOutcome technician { nightNurse with daytimeTransferFeasible := false }
  == .leaveOrExtension
#guard nightOutcome technician { nightNurse with medicalCertificate := false } == .mayBeObliged
/- After birth, within the national period, with a certificate. -/
#guard nightOutcome bottleFeedingMother ⟨false, true, true, false⟩ == .leaveOrExtension

/-! ## Art. 8 -/

/-- A national regime: 6 weeks before, 10 after, 2 compulsory after confinement. -/
def regimeA : LeaveRegime := ⟨6, 10, true, 0, 2⟩
#guard regimeA.complies
#guard regimeA.total == 16

/-- A regime of 8 + 6 weeks with 2 compulsory weeks before and 6 after: complies. -/
def regimeB : LeaveRegime := ⟨8, 6, true, 2, 6⟩
#guard regimeB.complies

/- 13 weeks: too short. -/
#guard !LeaveRegime.complies ⟨4, 9, true, 0, 2⟩
/- Compulsory weeks larger than the leave allocated after confinement. -/
#guard !LeaveRegime.complies ⟨12, 2, true, 0, 3⟩

/-! ## Art. 9 -/

#guard compliesArt9 technician true true 0
#guard !compliesArt9 technician true true 4500
#guard !compliesArt9 technician true false 0
#guard compliesArt9 bottleFeedingMother true false 4500

/-! ## Art. 10 -/

/-- A dismissal for poor performance notified during pregnancy, no exception. -/
def performance : Dismissal :=
  { worker := technician
    pregnancyStart := ⟨2026, 3, 2⟩
    leaveEnd := ⟨2027, 2, 26⟩
    preparatoryStep := ⟨2026, 9, 1⟩
    notification := ⟨2026, 9, 15⟩
    connectedWithCondition := false
    exceptionalCase := false
    writtenGrounds := true }
#guard performance.inPeriod performance.notification
#guard !performance.compliesArt10

/-- Closure of the whole establishment, permitted under national law, written grounds. -/
def closure : Dismissal := { performance with exceptionalCase := true }
#guard closure.compliesArt10
/- The same without written grounds breaches Art. 10(2). -/
#guard closure.lawfulArt10_1 && !({ closure with writtenGrounds := false } : Dismissal).compliesArt10
/- Where national law requires the labour inspectorate's consent, it must be given. -/
#guard !({ closure with consentRequired := true } : Dismissal).compliesArt10
#guard ({ closure with consentRequired := true, consentGiven := true } : Dismissal).compliesArt10

/-- Paquay (paras. 17 to 21): maternity leave ended on 31 December 1995; during the pregnancy
    the employer advertised her post on 27 May 1995; the dismissal was notified on
    21 February 1996. The start of pregnancy (1 February 1995) is assumed; the judgment does not
    give it. The Belgian extension of the protected period to 31 January 1996 is not used. -/
def paquayFacts : Dismissal :=
  { worker := { recentlyGaveBirth := true, informedEmployer := true }
    pregnancyStart := ⟨1995, 2, 1⟩
    leaveEnd := ⟨1995, 12, 31⟩
    preparatoryStep := ⟨1995, 5, 27⟩
    notification := ⟨1996, 2, 21⟩
    connectedWithCondition := true
    exceptionalCase := false
    writtenGrounds := true }
#guard !paquayFacts.inPeriod paquayFacts.notification
#guard !paquayFacts.lawfulArt10_1

/-- A dismissal unconnected with her condition, decided and notified after the leave ended:
    Art. 10 no longer applies. -/
def afterLeave : Dismissal :=
  { paquayFacts with connectedWithCondition := false, preparatoryStep := ⟨1996, 2, 1⟩ }
#guard afterLeave.compliesArt10

/- The last day of maternity leave is still in the period. -/
#guard !({ afterLeave with notification := ⟨1995, 12, 31⟩, writtenGrounds := false } :
  Dismissal).compliesArt10

/-- Porras Guisado: a pregnant worker dismissed in a collective redundancy, grounds and
    selection criteria in writing. -/
def collective : Dismissal :=
  { performance with
    exceptionalCase := true
    writtenGrounds := Dismissal.collectiveRedundancyGrounds true true }
#guard collective.compliesArt10
#guard !Dismissal.collectiveRedundancyGrounds true false
#guard !Dismissal.nationalRegimeComplies false true

/- A pregnant worker who has not told her employer: Art. 10 is not engaged. -/
#guard ({ performance with worker := technicianSilent } : Dismissal).compliesArt10

/-! ## Art. 11 -/

/-- Sick pay at 70 % of 1 000 euros a week, no ceiling, 6 months' qualifying period. -/
def schemeA : Allowance := { amount := 75000, sickPay := 70000, qualifyingMonths := 6 }
#guard schemeA.complies
#guard !({ schemeA with amount := 65000 } : Allowance).complies
/- A ceiling of 600 euros a week lowers the benchmark. -/
#guard ({ schemeA with amount := 60000, ceiling := some 60000 } : Allowance).complies
/- Twelve months is the maximum; thirteen fails. -/
#guard ({ schemeA with qualifyingMonths := 12 } : Allowance).complies
#guard !({ schemeA with qualifyingMonths := 13 } : Allowance).complies
#guard Art11Case.maternityLeave.sickPayBenchmarkApplies
#guard !Art11Case.protectiveMeasure.sickPayBenchmarkApplies

/-! ## Arts. 13, 13a, 13b and 14 -/

#guard delegationPeriodEnd 0 == ⟨2024, 7, 26⟩
#guard delegationPeriodEnd 1 == ⟨2029, 7, 26⟩
#guard reportDeadline 0 == ⟨2023, 10, 26⟩
#guard oppositionDeadline 1 == ⟨2029, 4, 26⟩
/- A delegated act notified on Friday 5 June 2026: two months end on Wednesday 5 August 2026,
   extended to Monday 5 October 2026. -/
#guard objectionPeriodEnd [] ⟨2026, 6, 5⟩ false == ⟨2026, 8, 5⟩
#guard objectionPeriodEnd [] ⟨2026, 6, 5⟩ true == ⟨2026, 10, 5⟩
/- Notified on 31 December 2026: the period ends on 28 February 2027 (a Sunday), moved to
   Monday 1 March 2027. -/
#guard objectionPeriodEnd [] ⟨2026, 12, 31⟩ false == ⟨2027, 3, 1⟩
#guard delegatedActInForce [] ⟨2026, 6, 5⟩ ⟨2026, 6, 6⟩ true false false false
#guard !delegatedActInForce [] ⟨2026, 6, 5⟩ ⟨2026, 8, 5⟩ false false false false
#guard delegatedActInForce [] ⟨2026, 6, 5⟩ ⟨2026, 8, 6⟩ false false false false
#guard delegatedActInForce [] ⟨2026, 6, 5⟩ ⟨2026, 7, 1⟩ false false false true
#guard !delegatedActInForce [] ⟨2026, 6, 5⟩ ⟨2026, 9, 1⟩ false true false false
#guard transpositionDeadline == ⟨1994, 10, 19⟩

end EuLaw.Social.PregnantWorkersTests
