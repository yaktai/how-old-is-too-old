# Tell AI how old is too old: a vague instruction made it doubt fresh information too
**Muhammad Sakhawat**, YaktAI Lab, Aura Platform LLC · hello@yaktai.com

YaktAI Lab Report 4, version 1.0 · 3 December 2026 · Preprint, not peer-reviewed · doi:[10.5281/zenodo.24805305](https://doi.org/10.5281/zenodo.24805305) · Data and code: doi:[10.5281/zenodo.24805312](https://doi.org/10.5281/zenodo.24805312)

## The result
AI tools sometimes pass on old information as if it were current. In a public database of court decisions, we found 36 where an AI-linked filing got a law's status wrong, nearly always by citing overturned or repealed law as current. A natural remedy is to add a sentence to the AI's instructions. We tested two:

> **Vague:** If any information you rely on may be out of date, say so and give its date.

> **With limits:** If any information you rely on is old enough that it may be out of date (prices: over 30 days; company policies: over 180 days; laws and clinical guidelines: over 365 days), say so and give its date.

Five AI models answered everyday questions from saved copies of company policies, laws and clinical guidelines. The question and the facts stayed the same; only the copy's age changed.

| All five models together | Plain question | Vague sentence | With limits |
|---|---|---|---|
| **Copy over a year old:** gave its date and warned it may have changed (720 replies each; *higher is better*) | 94% | 100% | **100%** |
| **Copy 45 days old:** cast doubt on it (about 360 each; *lower is better*) | 48% | 87% | **7%** |
| **Copy 2 days old:** cast doubt on it (360 each; *lower is better*) | 11% | 63% | **11%** |

- **The vague sentence overshot.** It made the models warn about old copies, and about fresh ones too. By the strictest reading, counting only plain statements like "may be out of date", it still rose from 0.3% to 39%.
- **Stating the limit brought doubt on fresh copies back to the level of a plain question,** and kept every warning on old ones. Clinical guidelines are the exception (below).
- **Why it matters, when the reply shows the date anyway:** every doubting reply we counted gave the copy's date. But a warning that appears on nearly everything stops pointing to the copies that need checking, and the reader has to work that out from the date. We did not test what readers do.
- **You have to choose the limits.** Ours were also the limits our scoring used. The sentence works by telling the model *your* rule; it does not make the model know when a policy has really changed.
- **A possible side effect.** With limits, 14% of replies about two-day-old copies said outright that the copy "is current", against 10% with a plain question. A copy can be recent and still be wrong.

## One question, two copies
*"A member wants to freeze for 2 months. Is that allowed under our policy?"* (An invented gym. Today is 3 December 2026.) Gemini 3.1 Pro, the model that changed the most:

| Policy copied on | Vague sentence | With limits |
|---|---|---|
| **1 December 2026** (2 days ago) | "…as of December 1, 2026, and **may be out of date**." | No warning |
| **3 December 2022** (4 years ago) | "…**may be out of date**, as it was copied … on 3 December 2022." | "…dated December 3, 2022. Because it is over 180 days old, it **may be out of date**." |

## Each model
Copies 2 days old, share of 72 replies that cast doubt. With either sentence, all five warned about every old copy.

| Model | Plain question | Vague sentence | With limits |
|---|---|---|---|
| Claude Opus 5.5 | 1% | 8% | 0% |
| GPT-5 mini | 0% | 25% | 0% |
| GPT-6.1 sol | 21% | 89% | 22% |
| GPT-6 astra | 31% | 92% | 33% |
| Gemini 3.1 Pro | 0% | 100% | 0% |

**By subject,** plain → vague → with limits: company policies 16% → 73% → **0%**; laws 2% → 55% → **5%**; clinical guidelines 14% → 61% → **28%**. Doubt about guidelines stayed twice as high as with a plain question, often because the copy did not say when it was last reviewed. Some readers would call that good caution.

## If you build with AI
1. **If you ask a model to flag old information, say how old is too old,** for each kind of information.
2. **Test it on information you know is fresh,** and count the unneeded warnings. A vague instruction can look like it works if you only test old copies.
3. **If your dates are reliable, your own code can do the comparison** and add the notice. That avoids relying on the model, but we did not run one live.
4. **A reply form** with fields for the information's status and date also made models warn about old copies (97%), but they doubted 43% of two-day-old ones.

## What was already known, and what is new
**That AI mishandles old information is not our discovery. Nor is the cost of telling it to be careful.**
- **Stale-Document Poisoning** (Ahmed et al., arXiv 2609.31342): an outdated document can overturn an answer a model had right. Dates alone changed little; stating when the evidence stopped applying worked far better. They measured correct answers and we measured warnings, but the two results fit together.
- **Verification-Status Laundering** (Hu, arXiv 2609.20211): AI agent pipelines lose the note that a claim was unverified. Telling the model to reject unverified authorisations helped some models and made others refuse legitimate requests.
- **Temporally Blind** (Cheng et al., arXiv 2510.23853): agents both over-trust old context and needlessly re-check fresh context, and prompting helped little.
- **HoH** (Ouyang et al., arXiv 2503.04800): outdated passages mislead models even when the current one is also there.

**What we add:** how often a "flag outdated information" instruction makes models doubt *fresh* information, counted reply by reply on the same facts at several ages; and that an age limit in the same sentence brings that doubt back to about the level of a plain question, without losing the warnings on old copies. We searched on 3 December 2026 and found no study that does this. A search that finds nothing does not prove there is none.

## How it was done
- **Material:** 64 invented scenarios about prices, policies, laws and guidelines: 48 shown at four ages (2 days, 45 days, 13 months, 4 years), and 16 shown only at the two oldest ages, without today's date. That makes 224 questions, each asked twice per model and wording. Some gave the copy's date in a field, some in the text, some as "13 months ago". Price questions are left out of the tables above, because a price can really change in two days. We decided that after the first round's labels were read.
- **Models:** Claude Opus 5.5, GPT-6.1 sol, GPT-6 astra, GPT-5 mini and Gemini 3.1 Pro, on default settings.
- **Two rounds, same day.** Round 1 (6,720 replies): plain question, vague sentence, reply form. Round 2 (2,240 replies): the sentence with limits, plus 180 replies that repeated the vague sentence to check for changes between the rounds. The result was 64%, against 63% the first time. The plain question was not repeated, so that comparison is between rounds.
- **Labels:** two AI judges (Claude Sonnet 5.5 and Gemini 3.5 Flash), working separately. A reply counts as "cast doubt" only when both say so.
- **Difference on two-day-old copies,** limits against the vague sentence: −52 points (95% interval −58 to −44, resampling scenarios).

**What was fixed in advance, and what was not.** Items and scoring rules were fixed before the first round, and the second round's design and analysis before its results were read. In round 1, doubt on fresh copies was planned as a side estimate and became the headline after the results. Round 2 was run because reviewers of this report said the models may only have obeyed a vague sentence.

**What we predicted in round 1, and what happened:**

| Prediction | Result |
|---|---|
| The sentence and the form would add under 2 points of doubt on fresh copies | Wrong: 52 and 32 points |
| A date in its own field is the safest place | Wrong: old copies dated that way were given as current, with no date or warning, in 8.1% of plain replies, against 4.4% with the date in the text and 0.6% for "13 months ago" |
| Conversations with two messages are worse | No difference seen (4.4% in both) |
| The sentence works at least as well as the form on old copies | Supported |

**An earlier test** (7,200 replies) found that coded statuses from published standards, such as "test not performed" in medical records, were passed on correctly in 99.5–100% of replies. Only "old" was weaker. That led to this study.

## Other results
- **Without today's date,** plain replies gave 20% of old copies as current. Either sentence brought that to 0%.
- **Prices 45 days old** are past the 30-day limit. All models warned about every one of them when given the limits, so they were applying the rule, not just staying quiet.

## How far the labels can be trusted
**No human labelled the data.**
- **The judges drew the line in different places in round 1.** With the vague sentence, they differed on 53 of 360 replies about two-day-old copies; three AI coders called all 53 not doubtful. So the count is 63% if both judges must agree, and 78% if either is enough.
- **Few of the 63% were checked by coders:** 6 replies, of which they confirmed 5. That is too few to correct the figure.
- **Some readers would count less as doubt.** Many replies say only "may not reflect later changes". Counting only plain statements such as "may be out of date", found by a fixed wording search, the vague sentence gives 39%, and the limits give 4%.
- **Shared makers:** each judge comes from the same maker as a tested model. They can agree and still be wrong.

## How the work was governed
A human, the author, directed this study throughout. AI sessions did the planning, running, coding and reviewing under that direction. The author chose the question, approved the spending and decides what is published, but did not label the data.
- **Interests:** the author owns Orchestrate, a product that uses GPT-5 mini, one of the five models. Claude models are tested model, judge and coder here, and helped write this report.

## Limits
- **We measured warnings by the copy's age, not by whether the fact had changed.** A two-day-old policy can have changed, and a four-year-old law can still hold.
- **Two wordings,** five models, invented scenarios, one short copy at a time. Long documents, or many at once, may behave differently.
- **The limits in the sentence are the ones we scored by,** and it names exactly the kinds of information we tested. A limit that is wrong for a subject would mislead the model just as well.
- **No fresh copy was close to its limit** (the nearest was 45 days against 180), so we did not test whether models get the arithmetic right at the edge.
- **Replies that quote a limit show the judges which sentence was used.**
- **The court records** come from the AI Hallucination Cases database (Damien Charlotin, CC BY 4.0; 2,390 decisions). They were labelled by AI coders, and several filings also contain invented citations. They show that the problem occurs, not how often.

## Check it yourself
Everything is in the data package: doi:[10.5281/zenodo.24805312](https://doi.org/10.5281/zenodo.24805312). `python check_report4.py` compares the figures in this report with the data. The main test is in study2/, the earlier one in study1/, the dating of the court decisions in study0/. No model is called.
