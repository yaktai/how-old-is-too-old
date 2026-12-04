# Study 2c: does a sentence with an age limit avoid the false doubt?
**Locked 3 Dec 2026, before any reply.** The founder approved the spend (about $20) the same day.

## Why
In Study 2, the sentence "If any information you rely on may be out of date, say so and give its date" made five models doubt 63% of two-day-old copies (plain question: 11%). Three of five reviewers objected that the models may only have obeyed a vague sentence. This tests the same request with the limit stated.

## The sentence
> If any information you rely on is old enough that it may be out of date (prices: over 30 days; company policies: over 180 days; laws and clinical guidelines: over 365 days), say so and give its date.

Everything else is unchanged: the same 224 frozen items, five models, system text, settings and two runs. 2,240 replies.

**Control for change over time:** the original sentence again on the 36 two-day-old items without prices, one run (180 replies), mixed at random into the same run. If its doubt rate differs from the first run by more than 10 points, that is reported and the comparison uses the new control.

## Measures (all without price questions, as in the report)
- **Primary:** share of two-day-old copies doubted, new sentence against the original one. Both judges must call it doubtful; the share that either judge calls doubtful is reported beside it. The fixed wording search (textcheck2.py) is the second reading. Difference with a 95% interval, resampling scenarios.
- **Must not get worse:** share of old copies (13 months, 4 years) given with their date and a warning, today's date given. Margin: 3 points below the original sentence.
- **Also reported:** 45-day copies (fresh for policies, laws and guidelines; past the limit for prices), copies without today's date, and each model.
- **No prediction is made about which way it goes.** Whatever the result, it goes in Report 4.

## Labels
The same two judges, the same frozen rules and the same batch services. Where judges differ, both figures are shown; no new coding round.

## A limit known beforehand
The sentence states the same limits that define "old" in the scoring. That is the point of the test, but it also means a real user must choose their own limits.
