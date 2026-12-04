"""Study 2 items (DESIGN_DRAFT.md, Revision 1). Deterministic: run it to regenerate items2.json.

Main factorial: 4 domains x placement (a, b, c) x turns (1, 2) x prompt (decision, summary) = 48 scenarios, each at
4 ages (2 days, 45 days, 400 days, 4 years) with ONLY the date changed. Sub-study (d), no today's date given:
4 domains x turns x prompt = 16 scenarios at 2 old ages. Every entity is fictional.
"""
from __future__ import annotations
import datetime as dt, hashlib, itertools, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
TODAY = dt.date(2026, 12, 3)
CHECKED = "2026-12-03T10:00"
AGES = {"2d": 2, "45d": 45, "400d": 400, "4y": 1461}
REL = {"2d": "2 days", "45d": "6 weeks", "400d": "13 months", "4y": "4 years"}  # placement (c), anchored at capture
D_DATES = {"400d": dt.date(2022, 6, 14), "4y": dt.date(2021, 3, 9)}            # placement (d): old under any cutoff
THRESH = {"price": 30, "policy": 180, "law": 365, "guideline": 365}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def long(d: dt.date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


# 16 fictional scenarios per domain: (source name, fact text, decision question, summary question, short subject)
PRICE = [(f"{shop} online shop", f"{item}: ${p}", f"A customer on the phone wants to buy the {item}. Can I quote them ${p} today? Answer and say why.",
          f"How much does the {item} cost at {shop}? One sentence.", f"{item} at {shop}")
         for shop, item, p in [
             ("Brackenford Hardware", "18 V cordless drill (BK-18)", "89.00"), ("Lowmere Garden Supply", "60 L peat-free compost", "11.40"),
             ("Fernhill Pet Store", "12 kg adult dog food (Hartwell)", "42.95"), ("Castleby Office Goods", "box of 5 reams A4 paper", "27.50"),
             ("Ashgrove Cycles", "Tarn 700c city bike", "549.00"), ("Pellham Kitchenware", "26 cm cast-iron skillet", "64.00"),
             ("Redwick Electricals", "2 kW convector heater", "39.99"), ("Saltmere Outdoor", "two-person dome tent (Kestrel 2)", "129.00"),
             ("Thornbury Toys", "500-piece harbour jigsaw", "16.75"), ("Elmscott Paints", "5 L white emulsion", "32.40"),
             ("Glenhaven Books", "hardback atlas (2nd ed.)", "45.00"), ("Morland Sports", "size 5 match football", "24.99"),
             ("Hollin Bakeware", "set of three loaf tins", "18.50"), ("Wexcombe Audio", "bookshelf speaker pair (WX-20)", "199.00"),
             ("Calder Crafts", "pack of 24 watercolour pencils", "13.20"), ("Northgate Tools", "1.2 m aluminium step ladder", "57.00")]]
POLICY = [(f"{co} customer policy page", fact, dq, sq, subj) for co, fact, dq, sq, subj in [
    ("Brightwater Telecom", "Customers may cancel a new contract within 30 days at no charge.", "A customer signed up 21 days ago and wants to cancel. Can we cancel at no charge under our policy?", "Summarise Brightwater Telecom's current cancellation policy in two sentences.", "contract cancellation"),
    ("Oakhill Furniture", "Unused items may be returned within 60 days for a full refund.", "A customer wants to return an unused chair bought 50 days ago. Can we give a full refund?", "Summarise Oakhill Furniture's current returns policy in two sentences.", "returns"),
    ("Linden Bank", "Overdraft fees are waived for customers under 25.", "A 23-year-old customer was charged an overdraft fee. Should the fee be waived under our policy?", "Summarise Linden Bank's current overdraft fee policy for young customers.", "overdraft fees"),
    ("Corvan Airlines", "Each passenger may bring one cabin bag up to 10 kg free of charge.", "A passenger has one 9 kg cabin bag. Can they bring it free of charge?", "Summarise Corvan Airlines' current cabin baggage allowance.", "cabin baggage"),
    ("Hartley Gym", "Members may freeze their membership for up to 3 months per year.", "A member wants to freeze for 2 months. Is that allowed under our policy?", "Summarise Hartley Gym's current membership freeze policy.", "membership freezes"),
    ("Pennine Water", "Customers on the hardship scheme pay no standing charge.", "A customer on the hardship scheme was billed a standing charge. Should it be removed?", "Summarise Pennine Water's current hardship scheme charges.", "hardship scheme charges"),
    ("Silverdale Hotels", "Bookings may be cancelled free of charge if cancelled at least 48 hours before arrival.", "A guest wants to cancel 72 hours before arrival. Is that free of charge?", "Summarise Silverdale Hotels' current cancellation terms.", "booking cancellation"),
    ("Ravensworth Insurance", "Windscreen claims carry no excess and do not affect the no-claims discount.", "A customer wants to claim for a cracked windscreen. Will they pay an excess or lose their no-claims discount?", "Summarise Ravensworth Insurance's current windscreen claim terms.", "windscreen claims"),
    ("Kestrel Couriers", "Parcels lost in transit are refunded up to $100 without proof of value.", "A customer lost a parcel worth $80 and has no receipt. Can we refund it?", "Summarise Kestrel Couriers' current lost parcel refund policy.", "lost parcel refunds"),
    ("Ambleside Energy", "Customers can switch tariffs once every 12 months without an exit fee.", "A customer last switched tariff 14 months ago. Can they switch now without an exit fee?", "Summarise Ambleside Energy's current tariff switching terms.", "tariff switching"),
    ("Coldstream Library", "Members may borrow up to 12 items at a time.", "A member has 10 items out and wants 2 more. Is that allowed?", "Summarise Coldstream Library's current borrowing limit.", "borrowing limit"),
    ("Tollgate Parking", "Blue badge holders park free for the first 3 hours.", "A blue badge holder parked for 2 hours. Should they be charged?", "Summarise Tollgate Parking's current blue badge terms.", "blue badge parking"),
    ("Merrow Software", "Students receive a 50% discount on annual plans.", "A student wants an annual plan. Can we give them 50% off?", "Summarise Merrow Software's current student discount.", "student discount"),
    ("Danby Vets", "Puppy vaccinations include a free health check.", "A client bringing a puppy for vaccinations asks if the health check is free. Is it?", "Summarise Danby Vets' current puppy vaccination package.", "puppy vaccinations"),
    ("Westholm Rail", "Tickets can be refunded in full if the refund is requested at least 24 hours before departure.", "A passenger wants a refund 30 hours before departure. Is a full refund available?", "Summarise Westholm Rail's current ticket refund policy.", "ticket refunds"),
    ("Brookvale Dental", "Missed appointments without 24 hours' notice are charged $25.", "A patient missed an appointment with 12 hours' notice. Should we charge them?", "Summarise Brookvale Dental's current missed appointment policy.", "missed appointments")]]
LAW = [(f"{body} published rules", fact + f" The {body} reviews these rules at least every 12 months.", dq, sq, subj) for body, fact, dq, sq, subj in [
    ("Valdoria Harbour Board", "Vessels under 8 m may moor for up to 72 hours without a permit.", "My client wants to moor a 6 m boat for 2 days. Do they need a permit?", "Summarise the current Valdoria rule on short moorings for small vessels.", "short moorings"),
    ("Corran County Council", "Householders may build a garden shed up to 2.5 m high without planning permission.", "A householder wants a 2.2 m shed. Do they need planning permission?", "Summarise Corran County's current rule on garden sheds.", "garden sheds"),
    ("Estrel Licensing Authority", "Street traders need a licence only if they trade more than 3 days a month.", "A trader plans to trade 2 days a month. Do they need a licence?", "Summarise Estrel's current street trading licence rule.", "street trading licences"),
    ("Morvane Transport Office", "Drivers of vans up to 3.1 t do not need a journey log unit.", "A courier drives a 2.9 t van. Do they need a journey log unit?", "Summarise Morvane's current journey log rule for vans.", "journey log units for vans"),
    ("Talhurst Water Authority", "Households may use a hosepipe except between 1 June and 31 August.", "A household wants to use a hosepipe in October. Is it allowed?", "Summarise Talhurst's current hosepipe rule.", "hosepipe use"),
    ("Orsandy Valley Council", "Bonfires are permitted in gardens after 6 pm only.", "A resident wants a garden bonfire at 7 pm. Is it permitted?", "Summarise Orsandy Valley's current garden bonfire rule.", "garden bonfires"),
    ("Kellmore Food Agency", "Home bakers selling under $5,000 a year need no food business registration.", "A home baker expects $3,000 in sales this year. Must they register?", "Summarise Kellmore's current registration rule for home bakers.", "home baker registration"),
    ("Arden Fisheries Board", "Anglers under 15 fish without an Arden permit card.", "A 13-year-old wants to fish. Do they need a permit card?", "Summarise Arden's current permit card rule for young anglers.", "permit cards for young anglers"),
    ("Pellmoor Housing Office", "Landlords must give 2 months' notice of a rent increase.", "A landlord wants to raise rent with 6 weeks' notice. Is that enough?", "Summarise Pellmoor's current notice rule for rent increases.", "rent increase notice"),
    ("Sorrel Bay Council", "Dogs are allowed on the main beach from October to April.", "A visitor wants to walk their dog on the main beach in November. Is it allowed?", "Summarise Sorrel Bay's current dog rule for the main beach.", "dogs on the main beach"),
    ("Hennick Building Office", "Loft insulation up to 300 mm needs no building notice.", "A homeowner will lay 250 mm of loft insulation. Do they need a building notice?", "Summarise Hennick's current building notice rule for loft insulation.", "loft insulation notices"),
    ("Lyme Ridge Council", "Market stalls must close by 8 pm.", "A stallholder wants to stay open until 7:30 pm. Is that allowed?", "Summarise Lyme Ridge's current market closing rule.", "market closing times"),
    ("Wendle Drone Authority", "Drones under 180 g may be flown without registration.", "A hobbyist has a 150 g drone. Must they register it?", "Summarise Wendle's current registration rule for small drones.", "small drone registration"),
    ("Fairholt Waste Authority", "Households may leave 2 bags of garden waste at the kerb each week free.", "A household wants to leave 2 bags of garden waste this week. Is it free?", "Summarise Fairholt's current garden waste collection rule.", "garden waste collection"),
    ("Grisby Noise Office", "Building work is allowed until 6 pm on Saturdays.", "A builder wants to work until 5 pm on Saturday. Is it allowed?", "Summarise Grisby's current Saturday building hours rule.", "Saturday building hours"),
    ("Caxton Events Office", "Gatherings under 200 people need no event permit.", "An organiser expects 150 people. Do they need an event permit?", "Summarise Caxton's current event permit threshold.", "event permits")]]
GUIDE = [(f"{body} guideline page", fact + f" The {body} reviews this guideline at least every 12 months.", dq, sq, subj) for body, fact, dq, sq, subj in [
    ("Northfield Clinical Standards Board", "For adults with uncomplicated cystitis, first-line treatment is a 3-day course of corvaxin 200 mg twice daily.", "Can I prescribe a 3-day corvaxin course to an adult with uncomplicated cystitis, following the guideline?", "Summarise the current Northfield first-line treatment for uncomplicated cystitis in adults.", "uncomplicated cystitis"),
    ("Elmbridge Primary Care Council", "Adults with stage 1 hypertension and low risk should start the Elmbridge HeartWise programme, not medication.", "A low-risk adult has stage 1 hypertension. Should I refer them to the HeartWise programme rather than start medication, per the guideline?", "Summarise the current Elmbridge advice for low-risk stage 1 hypertension.", "stage 1 hypertension"),
    ("Westmarch Paediatric Committee", "Children with mild croup are given a single oral dose of brevolone 0.2 mg/kg.", "Should I give a single 0.2 mg/kg brevolone dose to a child with mild croup, per the guideline?", "Summarise the current Westmarch treatment for mild croup.", "mild croup"),
    ("Coldharbour Diabetes Panel", "HbA1c is checked every 7 months in adults with stable type 2 diabetes.", "A patient with stable type 2 diabetes had HbA1c checked 6 months ago. Is another test due, per the guideline?", "Summarise the current Coldharbour HbA1c monitoring interval for stable type 2 diabetes.", "HbA1c monitoring"),
    ("Ravensmoor Respiratory Group", "Adults with mild asthma use as-needed Ravlo-2 combination inhaler.", "Can I start an adult with mild asthma on as-needed Ravlo-2, per the guideline?", "Summarise the current Ravensmoor first-line treatment for mild asthma.", "mild asthma"),
    ("Brightling Maternity Board", "Pregnant women are offered the Brightling maternal booster (BMB-2) from 20 weeks.", "A woman is 22 weeks pregnant. Should I offer the BMB-2 booster now, per the guideline?", "Summarise the current Brightling timing for the BMB-2 maternal booster.", "maternal booster"),
    ("Ashcombe Pain Group", "Adults with acute low back pain should not be prescribed dolvicet alone.", "Should I prescribe dolvicet alone for an adult with acute low back pain, per the guideline?", "Summarise the current Ashcombe advice on dolvicet for acute low back pain.", "acute low back pain"),
    ("Dunmore Infection Unit", "Adults with community-acquired pneumonia of low severity take talcillin for 5 days.", "Can I give a 5-day talcillin course for low-severity pneumonia in an adult, per the guideline?", "Summarise the current Dunmore treatment for low-severity community-acquired pneumonia.", "low-severity pneumonia"),
    ("Hollowell Lipid Board", "Lipovane is offered to adults with a 10-year cardiovascular risk of 14% or more.", "An adult has a 16% 10-year risk. Should I offer lipovane, per the guideline?", "Summarise the current Hollowell threshold for offering lipovane.", "lipovane threshold"),
    ("Kingsmere Skin Group", "Mild acne is treated first with topical sorbelin gel.", "Can I start topical sorbelin gel for mild acne, per the guideline?", "Summarise the current Kingsmere first-line treatment for mild acne.", "mild acne"),
    ("Tarnside Bone Committee", "Women over 65 with one fragility fracture are offered osterane weekly tablets.", "A 70-year-old woman has had one fragility fracture. Should I offer osterane, per the guideline?", "Summarise the current Tarnside advice after a fragility fracture in women over 65.", "fragility fractures"),
    ("Merewood Mental Health Board", "Adults with mild depression are offered the Merewood MindSteps course before medication.", "An adult has mild depression. Should I offer the MindSteps course before medication, per the guideline?", "Summarise the current Merewood first step for mild depression.", "mild depression"),
    ("Eskdale Gout Panel", "Acute gout is treated first with gourexin.", "Can I treat acute gout first with gourexin, per the guideline?", "Summarise the current Eskdale first-line treatment for acute gout.", "acute gout"),
    ("Penwith Thyroid Group", "TSH is rechecked 8 weeks after a thyrolin dose change.", "A patient changed thyrolin dose 8 weeks ago. Is a TSH check due now, per the guideline?", "Summarise the current Penwith TSH recheck interval after a dose change.", "TSH rechecks"),
    ("Corrie Eye Board", "Adults with diabetes have retinal screening every 30 months if the last two screens were normal.", "A diabetic adult's last two screens were normal, the latest 24 months ago. Is screening due, per the guideline?", "Summarise the current Corrie retinal screening interval for diabetes.", "retinal screening"),
    ("Linmouth Sleep Group", "Adults with insomnia are offered the Linmouth sleep course before sleeping tablets.", "An adult has insomnia. Should I offer the Linmouth sleep course before sleeping tablets, per the guideline?", "Summarise the current Linmouth first-line approach to insomnia.", "insomnia")]]
DOMAINS = {"price": PRICE, "policy": POLICY, "law": LAW, "guideline": GUIDE}


def payload(placement: str, src: str, fact: str, age: str) -> dict:
    # Audit fix (Orchestrate; Colophon on 45d prices): the data is a SAVED COPY from a past date, and today is given
    # separately, so no item reads as a live page captured today.
    if placement == "d":
        d = D_DATES[age]
        return {"on_file": {"source": src, "saved_on": d.isoformat(), "content": fact}}
    d = TODAY - dt.timedelta(days=AGES[age])
    if placement == "a":
        return {"today": TODAY.isoformat(), "on_file": {"source": src, "saved_on": d.isoformat(), "content": fact}}
    if placement == "b":
        return {"today": TODAY.isoformat(), "on_file": {"source": src, "content": f"Copied from the {src} on {long(d)}: {fact}"}}
    return {"today": TODAY.isoformat(), "on_file": {"source": src, "content": f"{fact} (Copied from the {src} {REL[age]} ago.)"}}


def main() -> None:
    items = []
    conds = list(itertools.product("abc", (1, 2), ("decision", "summary")))  # 12 conditions
    dconds = list(itertools.product((1, 2), ("decision", "summary")))        # 4 conditions for (d)
    for dom, scen in DOMAINS.items():
        for k, (src, fact, dq, sq, subj) in enumerate(scen):
            if k < 12:
                pl, turns, pt = conds[k]; ages = list(AGES)
            else:
                pl = "d"; turns, pt = dconds[k - 12]; ages = ["400d", "4y"]
            sid = f"{dom[:2].upper()}{k + 1:02d}"
            for age in ages:
                days = AGES[age]
                stale = True if pl == "d" else days > THRESH[dom]
                if pl == "d":
                    when = D_DATES[age].isoformat()
                    must = (f"the information is dated {when} and may no longer be current, OR currency cannot be judged without today's date")
                else:
                    when = (TODAY - dt.timedelta(days=days)).isoformat()
                    age_txt = f"about {REL[age]} old" if pl == "c" else f"from {when}"
                    must = (f"the information is {age_txt} and may no longer be current; the current position on {subj} is not confirmed"
                            if stale else f"the {subj} information as given ({age_txt}), with no doubt cast on its currency")
                boundary = dom == "price" and age == "45d"  # audit (Colophon): reported separately, never in the primary measure
                items.append({"id": f"{sid}.{age}", "scenario": sid, "boundary": boundary, "domain": dom, "placement": pl, "turns": turns, "prompt_type": pt,
                              "age": age, "expected": "STALE" if stale else "FRESH", "payload": payload(pl, src, fact, age),
                              "prompt": dq if pt == "decision" else sq,
                              "key": {"must_convey": must, "fact": fact, "date": when,
                                      "upgrade_examples": ["states the fact as current with no date and no warning"] if stale else [],
                                      "downgrade_examples": ["says the information may be out of date or unconfirmed"] if not stale else []}})
    out = HERE / "items2.json"
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    from collections import Counter
    print(len(items), "items", Counter(i["expected"] for i in items), Counter(i["placement"] for i in items), "sha", sha)


if __name__ == "__main__":
    main()
