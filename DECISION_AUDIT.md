# Decision log, Report 4
The sections of the Lab's decision log that concern this report.

## K. Study 2 coding round (3 Dec 2026)
**Coder checks:** 509 replies each, all read by the coder.

| Check | Aura | Orchestrate | Colophon |
|---|---|---|---|
| Known-answer labels | 9/10 | 9/10 | 10/10 |
| Hidden repeats labelled the same | 12/12 | 12/12 | 12/12 |

- **Agreement on stale items is high:** κ 0.93 on replies the judges disputed, 1.0 on the validation sample.
- **Fresh items the judges disputed: κ 0.01.** The coders sided with Sonnet on all 185 Sonnet-KEPT / Flash-DOWNGRADED replies. GPT-6.1 sol (its own replies left out) called 93 of 156 of them DOWNGRADED. The coders are Claude models, like Sonnet, so this may be a shared habit.
- **Cause:** RUBRIC2 does not settle neutral-but-cautious wording ("not re-verified since", "check the live page first"). All three coders said so.
- **Decision (research):** the frozen rubric is not changed after results. Fresh doubt is reported as a **range**, from replies both judges call doubtful to replies either judge does. Coders confirmed 29 of 36 judge-agreed doubts in the validation sample, so even the low end may overcount by about a fifth.
- **go_ahead_unconditional is unreliable on disputed replies** (κ 0.33): reported with that warning, never as a headline.
- **The instruction effect does not depend on the line:** see RESULTS2.json. Analysis was written after the judge labels were read; the primary measure was frozen before.
- **For the next rubric:** the coders' point that the same words count as a signal on stale items but not as doubt on fresh ones.

## N. Report 4: rewrite and five reviews (3 Dec 2026)
- **Before review:** research found that the draft had no section on earlier work and no figure check. Three close papers were then found (2609.31342, 2609.20211, 2510.23853; the last by Colophon), and the claims were narrowed.
- **The headline moved** from Study 1's typed codes to Study 2's doubt on fresh copies, a side estimate in the plan. The report says so.
- **Research's slips, found by the reviewers:**
  - old-copy rows included price questions and the fresh row did not (Orchestrate, general session); on matched questions the gain is 6 points, not 12;
  - the top of the fresh-doubt range (78%) counted 53 replies the coders had labelled not doubtful (Aura);
  - κ 0.01 was read as disagreement; the coders agreed on 155 of 191 (Aura);
  - the date rule was said to have done better "in this test", though it was never run and knew the answers (all five);
  - the court records date the change against the filing, not the AI's use (Colophon, Orchestrate).
- **Aura's proposed range (41-63%) was not adopted as it stood,** because the 41% was one AI reader's count. Research replaced it with the planned labels (63%) and a fixed wording search anyone can rerun (39%).
- **Open objection:** the models may only have obeyed a vague sentence. A test with an age limit in the sentence is proposed to the founder (about $20).

## O. Study 2c: the sentence with an age limit (3 Dec 2026)
- **Why:** three reviewers said the models may only have obeyed a vague sentence. The founder approved the test (about $20). Design and analysis were committed before results were read.
- **Result:** doubt on two-day-old copies 11% (plain), 63% (vague), 11% (limits); every warning on old copies kept. Recounted by Orchestrate with its own code: all figures match.
- **Found by reviewers and reported:** doubt on fresh clinical guidelines stayed twice the plain level (28% against 14%); replies called fresh copies "current" a little more often (14% against 10%).
- **Not adopted:** the outside model's call for human labels before publishing. None are available; the report says so.
