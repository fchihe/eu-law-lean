import EuLawLean.Transport.RailPassengers

/-!
# Regulation (EU) 2021/782: tests with stylised cases

Every case is invented: journeys, prices and dates are illustrations, not real claims. Prices
are in euro cents.
-/

namespace EuLaw.Transport.RailPassengersTests

open EuLaw.Time EuLaw.Transport.RailPassengers

/-! ## Arts. 39 to 41: dates -/

#guard entryIntoForce == ⟨2021, 6, 6⟩
#guard !appliesOn ⟨2023, 6, 6⟩
#guard appliesOn ⟨2023, 6, 7⟩
-- Art. 6(4) (bicycle places) only from 7 June 2025.
#guard !appliesOn ⟨2024, 12, 1⟩ (art6para4 := true)
#guard appliesOn ⟨2025, 6, 7⟩ (art6para4 := true)
-- Art. 29(2): quality reports in 2023, 2025, 2027.
#guard qualityReportDue 2 == ⟨2027, 6, 30⟩
-- Art. 37(2): unless opposed, the delegation is extended to 6 June 2031.
#guard delegationPeriodEnd 1 == ⟨2031, 6, 6⟩

/-! ## Art. 2: exemptions -/

/-- 11 December 2026. -/
def today : Date := ⟨2026, 12, 11⟩

-- Art. 2(6)(a): an urban network may be exempted from re-routing (Art. 18) and compensation
-- (Art. 19), but not from the complaint mechanism (Art. 28) or ticket availability (Art. 11).
#guard exemptible .urbanSuburban today (.art 18)
#guard exemptible .urbanSuburban today (.art 19)
#guard !exemptible .urbanSuburban today (.art 28)
#guard !exemptible .urbanSuburban today (.art 11)
-- An urban exemption may cover bicycles (Art. 6); a regional one may not (Art. 2(8)).
#guard exemptible .urbanSuburban today (.art 6)
#guard !exemptible .regional today (.art 6)
-- Regional services: Art. 12(1) and Art. 18(3) until 7 June 2028 only.
#guard exemptible .regional today (.para 12 1)
#guard exemptible .regional ⟨2028, 6, 6⟩ (.para 18 3)
#guard !exemptible .regional ⟨2028, 6, 7⟩ (.para 18 3)
#guard !exemptible .regional ⟨2028, 6, 7⟩ (.para 12 1)
-- The rest of Art. 18 stays exemptible for regional services after 2028; the whole article
-- only before.
#guard exemptible .regional ⟨2029, 1, 1⟩ (.para 18 1)
#guard exemptible .regional today (.art 18)
#guard !exemptible .regional ⟨2029, 1, 1⟩ (.art 18)
-- Chapter V (persons with reduced mobility) is never exemptible for regional services.
#guard !exemptible .regional today (.para 24 1)
-- A steam heritage line (Art. 2(2)) may be exempted from everything except Arts. 13 and 14.
#guard exemptible .historicOrTouristic today (.art 19)
#guard !exemptible .historicOrTouristic today (.art 14)
-- Art. 2(5): real-time data duty (Art. 10) until 7 June 2030.
#guard exemptible .realTimeData today (.para 10 1)
#guard !exemptible .realTimeData ⟨2030, 6, 7⟩ (.para 10 1)
#guard !exemptible .realTimeData today (.art 18)

/-- Art. 2(4): a domestic exemption under Regulation 1371/2007 expiring on 3 December 2024,
    followed by an additional exemption until 3 December 2029. -/
def domestic : Exemption := .domesticAdditional ⟨2024, 12, 3⟩ ⟨2029, 12, 3⟩

#guard decide domestic.WellFormed
#guard exemptible domestic today (.art 19)
#guard exemptible domestic today (.point 20 2 'a')
#guard !exemptible domestic today (.point 20 2 'c')
#guard exemptible domestic today (.para 30 2)
#guard !exemptible domestic today (.art 18)
-- Not before the old exemption expires, and not after the additional period.
#guard !exemptible domestic ⟨2024, 12, 2⟩ (.art 19)
#guard !exemptible domestic ⟨2029, 12, 3⟩ (.art 19)
-- Six years would be too long.
#guard !decide (Exemption.domesticAdditional ⟨2024, 12, 3⟩ ⟨2030, 12, 3⟩).WellFormed

/-! ## Art. 19: compensation -/

-- A EUR 60 ticket, 75 minutes late: 25 %.
#guard compensation 0 { fare := .single 6000, delay := 75 } == 1500
-- 130 minutes late: 50 %.
#guard compensation 0 { fare := .single 6000, delay := 130 } == 3000
-- 59 minutes late: nothing.
#guard compensation 0 { fare := .single 6000, delay := 59 } == 0
-- A EUR 120 return ticket without leg prices, return leg 125 minutes late: half of EUR 60.
#guard compensation 0 { fare := .returnTicket 12000 none, delay := 125 } == 3000
-- The same ticket showing EUR 70 for the delayed leg.
#guard compensation 0 { fare := .returnTicket 12000 (some 7000), delay := 125 } == 3500
-- A three-leg contract of EUR 300, the delayed leg a third of it, 65 minutes late.
#guard compensation 0 { fare := .multiLeg 30000 1 3, delay := 65 } == 2500
-- Rounding down: EUR 9.99 at 25 % gives EUR 2.49.
#guard compensation 0 { fare := .single 999, delay := 60 } == 249
-- Art. 19(8): with a EUR 4 threshold, a EUR 12 ticket 70 minutes late gives nothing.
#guard compensation maxThreshold { fare := .single 1200, delay := 70 } == 0
#guard compensation maxThreshold { fare := .single 1600, delay := 70 } == 400
-- Art. 19(10): a storm the undertaking could not avoid; cable theft; a trespasser.
#guard compensation 0 { fare := .single 6000, delay := 130, cause := .extraordinary true } == 0
#guard compensation 0 { fare := .single 6000, delay := 130, cause := .thirdParty true } == 0
-- An avoidable third-party event, a strike of own staff, a signalling failure of the
-- infrastructure manager: compensation is due.
#guard compensation 0 { fare := .single 6000, delay := 130, cause := .thirdParty false } == 3000
#guard compensation 0 { fare := .single 6000, delay := 130, cause := .ownStaffStrike } == 3000
#guard compensation 0
  { fare := .single 6000, delay := 130, cause := .infrastructureOrStationManager } == 3000
-- Art. 19(9): informed before buying; Art. 19(1): ticket reimbursed under Art. 18.
#guard compensation 0 { fare := .single 6000, delay := 130, informedBeforePurchase := true } == 0
#guard compensation 0 { fare := .single 6000, delay := 130, reimbursedUnderArt18 := true } == 0
-- Art. 19(4): 90 minutes late, 40 of them outside the Union: only 50 count.
#guard compensation 0 { fare := .single 6000, delay := 90, delayOutsideUnion := 40 } == 0
#guard compensation 0 { fare := .single 6000, delay := 140, delayOutsideUnion := 40 } == 1500

/-! ## Time limits: "30 days" (Arts. 12(7), 18(5)) and "one month" (Art. 19(7)) -/

-- A request on Monday 1 February 2027: 30 days end on 3 March, one month on 1 March.
#guard reimbursementDeadline [] ⟨2027, 2, 1⟩ == ⟨2027, 3, 3⟩
#guard compensationDeadline [] ⟨2027, 2, 1⟩ == ⟨2027, 3, 1⟩
-- A request on Monday 1 March 2027: 30 days end on 31 March, one month on 1 April.
#guard reimbursementDeadline [] ⟨2027, 3, 1⟩ == ⟨2027, 3, 31⟩
#guard compensationDeadline [] ⟨2027, 3, 1⟩ == ⟨2027, 4, 1⟩
#guard vendorPaymentDeadline [] ⟨2027, 3, 1⟩ == ⟨2027, 3, 31⟩
-- Art. 15(1): advance payment 15 days after identification on 2 March 2027.
#guard advancePaymentDeadline [] ⟨2027, 3, 2⟩ == ⟨2027, 3, 17⟩

/-! ## Art. 18: re-routing -/

#guard optionsOffered 60 == [.reimbursement, .rerouteEarliest, .rerouteLater]
#guard optionsOffered 45 == []
-- Options communicated 90 minutes after the scheduled departure: no self-re-routing as of
-- right; communicated after 120 minutes, or never: the passenger may book a coach.
#guard !maySelfReroute (some 90) false
#guard maySelfReroute (some 90) true
#guard maySelfReroute (some 120) false
#guard maySelfReroute none false

/-! ## Art. 20: assistance -/

#guard mealsDue { delay := 65 }
#guard !mealsDue { delay := 50 }
#guard mealsDue { delay := 0, cancelled := true }
-- Five nights needed after a flood (Art. 19(10)(a)): three nights; after a strike: five.
#guard hotelNights { delay := 600, nightsNeeded := 5, cause := .extraordinary true } == 3
#guard hotelNights { delay := 600, nightsNeeded := 5, cause := .ownStaffStrike } == 5
#guard blockedTrainTransportDue { delay := 70, blockedOnTrack := true }
#guard !blockedTrainTransportDue { delay := 40, blockedOnTrack := true }

/-! ## Art. 12: through-tickets -/

/-- Two tickets bought together from a railway undertaking's website. -/
def fromUndertaking : Sale :=
  { seller := .railwayUndertaking, singleTransaction := true, amountPaid := 9000 }

/-- An online vendor combines two tickets of different undertakings for EUR 90. -/
def fromVendor : Sale :=
  { seller := .ticketVendor, singleTransaction := true, combinedOnOwnInitiative := true,
    amountPaid := 9000 }

#guard undertakingLiableForConnections fromUndertaking
#guard !undertakingLiableForConnections { fromUndertaking with separateContractsNotice := true }
#guard !undertakingLiableForConnections { fromUndertaking with singleTransaction := false }
-- Art. 12(4): EUR 90 back plus EUR 67.50.
#guard vendorPayout fromVendor == 15750
#guard vendorPayout { fromVendor with separateContractsNotice := true } == 0
#guard vendorPayout { fromVendor with seller := .tourOperator } == 15750
-- Art. 12(1): a sole undertaking running a regional and a long-distance train.
#guard mustOfferThroughTicket true [.regional, .longDistance]
#guard !mustOfferThroughTicket true [.urban, .longDistance]
#guard !mustOfferThroughTicket false [.regional, .longDistance]

/-! ## Arts. 6, 7, 15 and 25 -/

#guard bicycleRefusalRights true true
#guard !bicycleRefusalRights true false
#guard bicyclePlacesRequired none none == 4
#guard bicyclePlacesRequired (some 8) none == 8
#guard bicyclePlacesRequired (some 8) (some 6) == 6
#guard bicyclePlacesRequired (some 8) (some 3) == 8
#guard owedUnderContract 3000 4500 == 4500
#guard owedUnderContract 3000 1000 == 3000
#guard advanceSufficient true 2100000
#guard !advanceSufficient true 2000000
#guard advanceSufficient false 500000
-- Art. 15(3): an advance of EUR 21 000 offset against a final award of EUR 90 000.
#guard remainingAfterAdvance 9000000 2100000 == 6900000
#guard !advanceReturnable false false
#guard advanceReturnable false true
-- A wheelchair of EUR 4 800 destroyed; EUR 300 for a rented one meanwhile.
#guard mobilityEquipmentCompensation 480000 30000 false == 510000
#guard mobilityEquipmentCompensation 480000 30000 true == 480000

/-! ## Chapter V: persons with disabilities and persons with reduced mobility -/

-- Art. 24(a): a Member State that allowed 36 hours.
#guard noticeHours 36 ⟨2026, 5, 1⟩ == 36
#guard noticeHours 36 ⟨2026, 6, 30⟩ == 36
#guard noticeHours 36 ⟨2026, 7, 1⟩ == 24
#guard noticeHours 48 ⟨2026, 5, 1⟩ == 36
#guard noticeHours 12 ⟨2026, 5, 1⟩ == 24
-- Notified 30 hours ahead: late under a 36-hour rule in May 2026, in time in July 2026.
#guard !notifiedInTime 36 ⟨2026, 5, 1⟩ (30 * 60)
#guard notifiedInTime 36 ⟨2026, 7, 1⟩ (30 * 60)
-- Art. 24(e): presentation lead.
#guard presentationLead none == 30
#guard presentationLead (some 45) == 45
#guard presentationLead (some 90) == 60
#guard assistanceLevel 24 today (48 * 60) none 40 true == .guaranteed
#guard assistanceLevel 24 today (48 * 60) none 20 true == .reasonableEfforts
#guard assistanceLevel 24 today (10 * 60) none 40 true == .reasonableEfforts
#guard assistanceLevel 24 today (48 * 60) none 40 false == .reasonableEfforts
-- Art. 23(1)(b): an accompanying person required by the undertaking travels free.
#guard accompanyingPersonFare true 6000 == 0
#guard accompanyingPersonFare false 6000 == 6000
-- Art. 11(4): no ticket office, no accessible machine, no other accessible means.
#guard mayBuyOnBoardAtNoExtraCost true false false false false false
#guard !mayBuyOnBoardAtNoExtraCost false false false false false false
#guard mayBuyOnBoardAtNoExtraCost false true false false false false
-- Art. 22(2): refusal on Friday 11 December 2026: reasons by Friday 18 December.
#guard reasonsDeadline [] today == ⟨2026, 12, 18⟩
-- Refusal on Monday 21 December 2026 with 25 December a holiday: by Tuesday 29 December.
#guard reasonsDeadline [⟨2026, 12, 25⟩] ⟨2026, 12, 21⟩ == ⟨2026, 12, 29⟩

/-! ## Arts. 28, 32 and 33: complaints -/

#guard mustHandleComplaints true 0
#guard !mustHandleComplaints false 8000
#guard mustHandleComplaints false 25000
-- Incident on 6 September 2026: three months end on Sunday 6 December, so Monday 7 December.
#guard complaintDeadline [] ⟨2026, 9, 6⟩ == ⟨2026, 12, 7⟩
#guard replyDeadline [] ⟨2026, 10, 15⟩ == ⟨2026, 11, 16⟩
#guard extendedReplyInTime ⟨2026, 10, 15⟩ ⟨2027, 1, 14⟩
#guard !extendedReplyInTime ⟨2026, 10, 15⟩ ⟨2027, 1, 15⟩
#guard enforcementBodyDeadline [] ⟨2027, 1, 14⟩ == ⟨2027, 4, 14⟩
#guard !mayEscalateWithoutReply [] ⟨2026, 10, 15⟩ ⟨2027, 1, 15⟩
#guard mayEscalateWithoutReply [] ⟨2026, 10, 15⟩ ⟨2027, 1, 16⟩
#guard acknowledgementDeadline [] ⟨2027, 1, 18⟩ == ⟨2027, 2, 1⟩
#guard procedureDeadline [] ⟨2027, 2, 1⟩ false == ⟨2027, 5, 3⟩
#guard procedureDeadline [] ⟨2027, 2, 1⟩ true == ⟨2027, 8, 2⟩
#guard informationDeadline [] ⟨2027, 2, 1⟩ false == ⟨2027, 3, 1⟩
-- Art. 33(4) to (6): an Austrian-licensed undertaking, incident in Italy.
#guard competentState .railwayUndertaking "AT" "IT" == "AT"
#guard competentState .stationOrInfrastructureManager "AT" "IT" == "IT"
#guard competentState .railwayUndertaking "AT" "IT" (some "DE") == "DE"
-- Art. 31(4): Cyprus, no railway system and no licensed undertaking.
#guard !enforcementObligationsApply true false false false
#guard enforcementObligationsApply false false false false

end EuLaw.Transport.RailPassengersTests
