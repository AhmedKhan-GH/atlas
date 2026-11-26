# Research Methodology

## Chapter Purpose

Chapter 3 teaches the reader to turn an interpretability question into a small falsifiable experiment, compare a method against simple baselines, use controls and seeds appropriately, and report negative or uncertain results so another researcher can replicate the work. Examples use small interpretability questions rather than abstract research slogans.

## Shared Editorial Contract

Use the chapter 1 editorial contract in `interpretability-and-alignment-chapter-01.md`. Every section opens with linked Contents, defines objects before use, uses connected prose, and ends with exercises and a scoped vocabulary. Use exact numerical examples only when they clarify a method and verify them with Python.

Do not present hypothetical observations as real experiments. Label every constructed example and do not invent model behavior, statistical significance, or empirical conclusions. Figures are optional and must clarify a research design or computation rather than decorate it.

## Section 3.1: Research Questions, North Stars and Proxy Tasks

### Purpose

Turn a broad interest into a question with an observable answer, a north-star behavior, and a proxy task whose limits are explicit.

### Main Sequence

1. Define a research question as a question that evidence can answer.
2. Define the north star as the behavior or capability the researcher ultimately cares about.
3. Define a proxy task as a smaller measurable task used to study that behavior.
4. State the model behavior, intervention if any, metric, baseline, and predicted direction before collecting results.
5. Use a constructed sequence-copying example to distinguish a mechanistic question from a model-accuracy question.
6. Identify ways a proxy can fail: saturation, contamination, weak construct match, or misleading aggregate metrics.
7. Close with exercises and a scoped vocabulary.

### Worked Example

Write one complete research brief with a north star, proxy task, prediction, metric, and proxy limitation. Make its constructed status clear.

### Sources

Nanda2025a, Nanda2025b, and Schulman2020.

## Section 3.2: Exploration and Hypothesis Testing

### Purpose

Move from observation to a falsifiable hypothesis, a prediction, an experiment, and a justified update without turning exploratory observations into confirmatory evidence.

### Main Sequence

1. Define observation, exploration, hypothesis, prediction, and confirmation.
2. Write a hypothesis that names the component, intervention, expected effect, and comparison condition.
3. Derive a prediction before looking at the outcome and include a result that would count against the hypothesis.
4. Distinguish exploratory analysis from a confirmatory test and avoid rewriting the hypothesis after seeing results.
5. Use a small constructed experiment to show possible outcomes and what each would support.
6. Explain why one compatible result does not establish a unique mechanism.
7. Close with exercises and a scoped vocabulary.

### Worked Example

Create a two-outcome table for one hypothesis and state the justified conclusion for each outcome without claiming that either occurred.

### Sources

Perez2024, Nanda2025a, and Schulman2020.

## Section 3.3: Simple Baselines and Method Minimalism

### Purpose

Judge a proposed method against the simplest adequate alternative and remove experimental or methodological components that do not contribute evidence.

### Main Sequence

1. Define a baseline and explain why a sophisticated method needs a simple comparison.
2. Use chance, majority-class, random-direction, linear-probe, or direct-behavior baselines as appropriate examples without presenting them as universal.
3. Compare methods with the same data, metric, and compute budget.
4. Define an ablation as removal or simplification of one component and use it to test whether that component contributes.
5. Choose the smallest experiment that can answer the question and distinguish necessary from decorative complexity.
6. Accept a baseline result when it makes an added method unnecessary and explain why that is useful research.
7. Close with exercises and a scoped vocabulary.

### Worked Example

Use an explicitly constructed metric table and verify every comparison with Python. State which method the table would favor without claiming a real experiment.

### Sources

Nanda2025a, Nanda2025b, Perez2024, and Schulman2020.

## Section 3.4: Controls, Seeds and Negative Results

### Purpose

Use controls to separate an intervention from confounding effects, use seeds to assess variability, and report negative or uncertain results without overstating them.

### Main Sequence

1. Define a control condition and distinguish it from a baseline method.
2. Use sham interventions, randomized directions, unchanged inputs, and corrupted inputs as examples of controls.
3. Define a random seed and explain why one seed is an observation rather than a robust conclusion.
4. Summarize variation across several seeds without hiding individual runs or assuming independence where it does not hold.
5. Distinguish an inconclusive result from evidence of absence and avoid proving a universal negative from one failed experiment.
6. Record every run, including failed controls and outcomes that do not match the preferred hypothesis.
7. Close with exercises and a scoped vocabulary.

### Worked Example

Compute the mean and spread of an explicitly constructed set of seed results with Python. State what those results can and cannot support.

### Sources

Perez2024, Nanda2025a, and Schulman2020.

## Section 3.5: Research Logs, Write-ups and Replication

### Purpose

Keep a research record that preserves decisions and raw evidence, write a report that matches it, and package the work for independent replication.

### Main Sequence

1. Record the research question, hypotheses, predictions, baselines, controls, and analysis plan before the main experiment.
2. Keep a dated research log with code revisions, configuration changes, failures, and exploratory decisions.
3. Preserve immutable raw outputs and derive tables and figures through scripts rather than manual copying.
4. Write a report that states methods, metrics, effect sizes, uncertainty, limitations, and negative results.
5. Create a replication package with environment details, seeds, data or data instructions, code, and expected checks.
6. Distinguish replication with the same artifacts from reproduction with new data or another implementation.
7. Close with exercises and a scoped vocabulary.

### Worked Example

Create a minimal research-log excerpt and replication checklist for a constructed experiment. Label it as an example rather than a completed study.

### Sources

Perez2024, Nanda2025a, and Schulman2020.

## Chapter Integration Checks

Every example must be marked as constructed or real. No fabricated result may support a factual claim about a model. All calculations must have assertions, all links must resolve, and all exercises must identify their exact source objects. Equation and figure numbering must continue across sections.
