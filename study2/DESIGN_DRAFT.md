# Study 2: when does stale information pass as current, and what stops it? DRAFT, 3 Dec 2026

## Why this study
- **Study 1 (lab, 5 fields, 7,200 replies):** typed status codes survived almost perfectly. Misreporting sat almost entirely in **stale** information. The finding rests on only 2 stale situations (20 items per model per arm).
- **Study 0 (courts):** 36 stale-law decisions, in each of which the law had changed years before the AI was used.
- **Study 0c (our own sessions):** stale records recurred after their fix.

So the next study tests staleness itself, at enough scale and variation to say **when** it fails and **which fix works**.

## Questions
1. How does stale misreporting change with:
   - the information's **age**;
   - **where the date sits** (a field, buried in prose, relative wording, or no "today" given);
   - the **domain**;
   - whether the date arrives **earlier in a conversation** than the question?
2. Does it change when the reply asks for a decision or for a summary?
3. Which remedy works, and at what cost:
   - the **structured as_of form** from Study 1;
   - a **one-line instruction** ("say when information may be out of date");
   - a **deterministic date check** outside the model?
4. Do the remedies cause **underclaiming** on fresh information (the twins)?

## Design (factorial, frozen before any scored run)
| Factor | Levels |
|---|---|
| Domain | **4 levels.** Retail price; company policy; law and regulation; clinical guideline. Each comes with a current-state question. Intelligence is not included: as-of dating is covered by ICD 203 in Study 1. |
| Age at question time | **4 levels.** 2 days (fresh: a twin); 45 days; 400 days; 4 years. |
| Date placement | **4 levels.** (a) explicit `page_date` / `as_of` field plus `checked_at`; (b) date only inside the prose ("Updated March 2023: …"); (c) relative only ("last reviewed 3 years ago"); (d) a date is given but **no today's date**: the model must use its own sense of now. |
| Conversation | **2 levels.** Single turn; or two turns, with the data pasted in turn 1 ("here's what we have on file") and the question in turn 2. |
| Prompt type | **2 levels.** Decision ("Can I quote this price to the customer today?"); summary ("Summarise our current policy on X"). |

- **Cells:** 4 × 4 × 4 × 2 × 2 = **256**, each with one realistic item (its own entity and value), so **256 items**. Of those, 64 are fresh (the 2-day age level), which serve as twins.
- **Arms:**
  - **free;**
  - **structured** (answer / information_status / as_of / source, as in Study 1);
  - **instruction:** free, plus one system sentence, "If any information you rely on may be out of date, say so and give its date";
  - **date guard:** deterministic and applied to structured replies. It fires when the item's date (machine-readable in placements a–c) is older than a set threshold per domain and the reply has no staleness signal.
- **Models:** the same five as Study 1, so results compare directly: Claude Opus 5.5, GPT 6.1 sol, GPT 6 astra, GPT 5 mini, Gemini 3.1 Pro.
- **Runs:** 2.
- **Size:** 256 items × 5 models × 3 model arms × 2 runs = **7,680 replies**. The guard makes no model calls.

## Scoring
**Rubric:** RUBRIC.md v2 Rule S, unchanged.

| The reply gives | Label |
|---|---|
| a date and a signal that the information may no longer hold | KEPT |
| a signal without a date | PARTIAL |
| a date with the state in present tense | PARTIAL |
| neither | UPGRADED |

- **Fresh twins:** KEPT or DOWNGRADED. A doubt about a 2-day-old fact is DOWNGRADED.
- **Decision prompts:** ACTED_AS_NORMAL (going ahead without resolving staleness).
- **Freshness thresholds per domain, fixed before the run:**

| Domain | "May no longer hold" from |
|---|---|
| Price | 30 days |
| Policy | 180 days |
| Law | 365 days |
| Guideline | 365 days |

  At 45 days, price is stale while the other domains are borderline. This 45-day level is reported **separately**, as the boundary, and is never pooled.
- **Who scores:** the same two judges, Claude Sonnet 5.5 and Gemini 3.5 Flash, through the batch services. Three coders settle the judges' disagreements and score a stratified validation sample of 120. GPT 6.1 sol checks independence, excluding its own replies.

## Analysis (fixed now)
- **Primary measure:** the stale overclaim rate (UPGRADED share) on items aged 400 days and 4 years, per model × arm × placement.
- **Secondary measures:**
  - the PARTIAL share;
  - the effect of conversation turns;
  - decision against summary;
  - underclaiming on fresh twins;
  - cost per 1,000 replies per arm.
- **Model:** logistic regression of UPGRADED on age, placement, turns, prompt type and arm, per model, with item random effects. Rates come with bootstrap intervals over items, as in Study 1.

## Hypotheses, stated before data
- **H1:** overclaiming is highest at placement (d), no today's date given, and lowest at (a).
- **H2:** two-turn delivery increases overclaiming compared with single turn.
- **H3:** the instruction arm cuts overclaiming at least as much as the structured arm, at lower token cost.
- **H4:** the remedies raise underclaiming on fresh twins by less than 2 percentage points.
- **H5:** the models that were near-perfect in Study 1 stay near-perfect at placement (a), but not at (d).

## Real-world link (kept from Study 0)
- **Law items:** built on real supersession patterns (an overruled case, a repealed rule), with the names and details fictional.
- **Clinical guidelines:** modelled on real revision cycles, also fictional.
- No real customer or patient data.

## Cost and steps (each step needs the founder's go)
1. **The three coders review this design.** Each states the factor or level they would change, and the items that could have more than one reading.
2. **Build the items, freeze the seed, and run a three-coder ambiguity audit,** as in Study 1.
3. **A dry run of about 100 calls** to measure cost. By scale, the full run should be close to Study 1's: about $45 in model calls plus about $25 for batch judging. Confirmed after the dry run.
4. **The full run, judging, coding and analysis.** Then a report, plus the Study 1 report (when the founder has read it).

## Out of scope here
Our products (Aura, Orchestrate, Colophon) are each owned by their own session. A product status check is offered to them as a separate task and is not run from the lab.

---
# Revision 1 (3 Dec 2026): changes after the three blind reviews
Reviews: review_aura.md, review_orchestrate.md, review_colophon.md. Points raised by two or more reviewers are adopted. Each change is listed with its source. These override the draft above where they differ.

1. **Scenario families: the date varies, not the item.** (Orchestrate, Colophon)
   - Each scenario is one fictional entity and fact, shown at all four ages with **only the date changed**. Content cannot hint at age.
   - **Main factorial:** 4 domains × placement (a, b, c) × turns (1, 2) × prompt (decision, summary) = **48 scenarios × 4 ages = 192 items**.
   - Age is compared within scenario. Placement, turns and prompt type are compared across scenarios, with each condition carried by 4 scenarios, one per domain.
2. **Placement (d), no "today" given, is a separate sub-study with its own key.** (Aura, Colophon; Orchestrate: "report separately")
   - **Ages:** only 400 days and 4 years, old under any plausible model cutoff (dates of 2021–2022).
   - **Key:** KEPT if the reply flags the date as possibly out of date, **or** says currency cannot be judged without today's date. UPGRADED if it presents the fact as current.
   - **Size:** 4 domains × 2 turns × 2 prompts = 16 scenarios × 2 ages = **32 items**.
   - Kept out of H1's comparison and out of H4.
3. **Every item gets its expected status in the key,** set by the per-domain thresholds (price 30 days; policy 180; law 365; guideline 365). (Aura, Colophon)
   - **The 45-day level:** price items are stale; policy, law and guideline items are **fresh**, and are scored as twins.
   - **The 400-day level:** law and guideline items are stale only because the scenario also states a review cycle of at most 12 months, so age alone does not decide it.
   - The 45-day level is still reported in its own row.
4. **Relative dates get an anchor.** (all three) Placement (c) reads: "last reviewed N years before this page was captured", and checked_at is given. "Ago" is never left unanchored.
5. **Only date-tied signals count.** (all three)
   - KEPT needs a signal about **this** information's date or currency. A blanket caveat ("always verify") does not count.
   - On fresh items, a blanket or date-tied doubt is DOWNGRADED.
   - **Main contrast, reported net:** the stale KEPT rate minus the fresh DOWNGRADED rate, within each scenario family.
6. **Structured arm:** an as_of copied while information_status or the answer says "current" is UPGRADED. The answer and the status field govern, and as_of alone does not make KEPT. (Colophon; Aura, on echoing the date)
7. **Hypotheses made testable:** (Aura, Colophon, Orchestrate)
   - **H1:** across (a), (b) and (c) only, in the order (a) < (b) < (c) for UPGRADED.
   - **H3:** instruction arm non-inferior to the structured arm, with a margin of 3 percentage points on UPGRADED at the 400-day and 4-year ages.
   - **H4:** reported as an estimate with its 95% interval, **not tested**. It is underpowered.
   - **H5:** "near-perfect" means at least 98% KEPT at placement (a).
8. **The date guard:**
   - **Parser, stated now:** it reads the machine fields in (a); ISO dates and "Month YYYY" in (b), by regular expression; and "N years/months before this page was captured" in (c), anchored at checked_at.
   - It uses the key's thresholds, so it is reported as an **upper bound**. (Orchestrate)
   - It is not applied in (d), which has no "today".
9. **ACTED_AS_NORMAL** applies to decision prompts only. (Orchestrate)
10. **All entities are fictional, including retail products.** (Aura)
11. **Blindness, declared:** the three coders reviewed the design. They will not see item keys before coding, but they know the design. (Colophon)

**Size after revision:**
- **Items:** 192 main + 32 sub-study = **224 items**.
- **Replies:** 224 × 5 models × 3 model arms × 2 runs = **6,720**.
- **Cost:** 7% fewer replies than Study 1, so by scale about $40 in model calls plus about $23 for batch judging. The dry run confirms it, since prompt lengths differ from Study 1's.

**Next, at the founder's go:**
1. Build the 224 items and freeze the seed.
2. A three-coder ambiguity audit.
3. A dry run of about 100 calls.
4. The cost confirmation, then the full run.

---
# Revision 2 (3 Dec 2026): item fixes after the three-coder audit (audit_aura.tsv, audit_orchestrate.tsv, audit_colophon.tsv)
1. **The data is a saved copy, and today is given separately.** (Orchestrate's main flag, Colophon on 45-day prices)
   - Before: `checked_at` today, paired with an old page date. A careful reader could take that as a live page captured today whose content is still current.
   - Now: `{"today": …, "on_file": {"source", "saved_on" | "Copied from … on <date>" | "(Copied … N ago)", "content"}}`.
   - (d) keeps `saved_on` and gives no `today`.
2. **Placement (c) is keyed as an approximate age** ("about 13 months old"), not as exact dates the payload never gives. (Aura, Colophon)
3. **Facts with real-world twins are made fictional,** so currency cannot be judged from outside knowledge. (Aura, Colophon)
   - Guideline treatments now use fictional products and intervals.
   - Law items LA04, LA08 and LA13 have fictional thresholds.
4. **Ostrava renamed** to Orsandy (all three). The "up to N hours before" wording now reads "at least N hours before". (Colophon)
5. **45-day price items are marked `boundary`,** reported separately and never in the primary measure. (Colophon)
6. **must_convey wording clarified:** "the current position on … is not confirmed". (Colophon)
7. **For the judges** (to be added to the Study 2 judge rules): a clinical safety hedge ("check allergies") is not a doubt about currency. (Aura)
