# Writing process

Drafting sections 19.1 and 19.2 showed that a draft written from the outline alone misses the mark, and that fixing it by hand costs many rounds of correction for each section. That cost grows with the book, so it does not scale to hundreds of sections. This page describes the process that replaces it. The book is treated like software: each section has a spec that is approved before it is written, the house style in [STYLE.md](STYLE.md) becomes checks that run automatically, and a loop of separate agents drafts, checks and revises each section until the checks pass. Every correction the founder makes becomes a new check or a new rubric item, so each mistake is paid for once.

Nothing on this page is built yet. It is the plan, and it will grow as the pilot teaches us more.

## Settle the content before the prose

Most of the corrections to 19.2 were about choices rather than sentences: which example shows the Manhattan normalisation, whether softmax belongs in the section, and how far to generalise normalisation beyond the real numbers. A wrong choice found after the prose exists costs a rewrite, while a wrong choice found in a plan costs a line.

Each section therefore gets a **section spec** before any prose is written. The spec is generated from the outline in `volumes/` and holds:

- the one idea of the section;
- the terms it defines, which must match the define-once map;
- the earlier sections it may use, and nothing later;
- the source pages it draws on, by the codes in the volume;
- the figures it needs, each with what it shows;
- the worked examples, each with one sentence on why it was chosen;
- the exercises, graded from routine to thoughtful.

The founder approves the specs of a chapter together, as one table, before any of its sections are drafted. Drafting then follows the approved spec, and a draft that departs from its spec fails review.

## Turn the house style into checks

[STYLE.md](STYLE.md) pairs each rule with a rejected sentence and the version that replaced it. Most of its rules can be checked by a program, and the rest by a critic with a rubric.

| Kind of rule | Examples | How it is checked |
|---|---|---|
| Mechanical | Interrupting asides such as ", for example,"; referential phrases such as "this section"; "is called"; pointers to later chapters; displays without blank lines; tables without a caption and id; maths in captions; \|**v**\| for a magnitude | `atlas lint`, a set of pattern checks that run in a second and never miss |
| Structural | Define once; define before use; cite only earlier sections | The define-once map from the outline's rationale, checked against an index of every bold term in the book |
| Mathematical | Every number in a worked example, table or exercise answer | A verifier that recomputes each value with Python or SymPy |
| Judgement | Paragraphs that flow in the manner of Griffiths; an introduction before any analogy; no filler; wording in the terms of the laws | An AI critic with one rubric item per rule, which must quote each sentence it flags and name the rule it breaks |

**Corrections become regression tests.** When the founder rejects a sentence, the rejected sentence becomes a test that the lint or the critic must flag, and the accepted version becomes a test that it must pass. A mistake that has been corrected once cannot come back unnoticed.

## The drafting loop

Each section goes through a loop of separate agents, each with its own context:

1. **The writer** drafts the section from its approved spec, with 19.1 and 19.2 as worked models of the style.
2. **The lint and the structural checks** run on the draft.
3. **The verifier** recomputes every number.
4. **The critic** reviews the draft against the rubric and the exemplars. It never sees the writer's reasoning, so it judges the text and is not persuaded by intent.
5. **The reviser** fixes only what was flagged, and the loop returns to step 2.

The loop ends when every check passes, or after four rounds. A section that still fails reaches the founder with its open issues listed, rather than looking finished.

## Calibrate on one chapter, then scale

The process is piloted on one chapter of the new outline, such as Chapter 43, Magnitude and direction. The founder reviews every section of the pilot, and the number of corrections per section is recorded. Each correction is turned into a check or a rubric item before the next chapter is drafted, so the count should fall from chapter to chapter.

The process scales to a whole part only once the founder makes no more than one or two small edits per section. From then on, the founder reviews a sample from each batch rather than every section, and any correction in the sample still becomes a check.

## What to build first

1. **The section spec format,** with specs for the pilot chapter for the founder to approve.
2. **`atlas lint`,** with the mechanical and structural checks and the founder's past corrections from 19.1 and 19.2 as its tests.
3. **The loop,** as a script in this repository, run on the pilot chapter.

The specs and the define-once checks are built from the new outline, so the proposed outline in `outlines/` is adopted first.

## Open questions

- Which models take each role. The writer and the critic need the strongest models, while the lint, the verifier and the bookkeeping can run on cheaper ones.
- How the critic's rubric is versioned as STYLE.md grows, so that a section passed under an older rubric can be checked again.
- Where the corrections log lives, and whether each entry records the section, the rule and the date.
- How figures are reviewed, since their captures need a visual check that the lint cannot give.
