# Tools for Reading Model Internals

## Chapter Purpose

Chapter 2 turns the mathematical objects of Chapter 1 into inspectable computations. The reader learns to capture activations, use established interpretability libraries, inspect pretrained sparse dictionaries, and record experiments so another researcher can reproduce them. Every code example must use a verified current API or carry an explicit verification limitation.

## Shared Editorial Contract

Use the chapter 1 editorial contract in `interpretability-and-alignment-chapter-01.md`. In particular, open with linked Contents, define objects before use, use exact examples, give meaningful equation IDs where needed, cite exact objects in exercises, and keep vocabulary tables limited to terms introduced in the section.

Code is a first-class part of this chapter. Do not invent function names, output values, cache keys, model names, or library behavior. Consult current official documentation and local sources. Prefer small local examples that run without model downloads. If an installed library is unavailable, verify syntax against official examples and state what was not executed. Do not add dependencies to the project to make an example run.

Each section must distinguish a figure generated from real computed data from a schematic. Do not fabricate activations, feature explanations, experiment logs, or model outputs.

## Section 2.1: Hooks and Activation Caching in PyTorch

### Purpose

Show how a forward hook observes a module's input or output during an ordinary forward pass, and how a small cache collects activations without changing the model.

### Main Sequence

1. Define modules, forward passes, activations, and tensor shapes in a small local network.
2. Define a forward hook and its callback signature. Register it on a chosen module and show the hook's position in the call sequence.
3. Run a small input through the model and record exact activation shapes and values with Python.
4. Store detached CPU copies in an activation cache. Explain when a computation graph is needed and when it only wastes memory.
5. Remove hooks with the returned handle and demonstrate that the cache does not alter model outputs.
6. Discuss hook ordering and the difference between reading and modifying activations without introducing later patching methods.
7. Close with exercises and a scoped vocabulary.

### Verification

Use a tiny PyTorch module with no pretrained weights. Assert output equality with and without caching and assert every cached value and shape.

### Sources

PyTorch documentation, TransformerLens2026a, and FiottoKaufman2024 as supporting sources.

## Section 2.2: TransformerLens and the TransformerBridge

### Purpose

Introduce HookedTransformer, HookPoint, activation caches, and the TransformerBridge through current TransformerLens conventions. Show how library hook names map to the residual states and block outputs from Chapter 1.

### Main Sequence

1. Define a HookPoint and a named activation cache.
2. Load or construct the smallest suitable local model configuration without a model download when possible.
3. Run with cache and inspect exact cache keys and tensor shapes.
4. Use a name filter to limit cached activations and explain why cache size matters.
5. Relate residual, attention, and MLP hook points to Chapter 1 computations.
6. Explain the role of TransformerBridge in the current API and distinguish it from the older direct model interface using official release documentation.
7. Close with exercises and a scoped vocabulary.

### Verification

Check TransformerLens release notes and current official examples. Execute only if the installed environment already supports the example. Report the exact version and any unexecuted path.

### Sources

TransformerLens2026a and TransformerLens2026b.

## Section 2.3: NNsight Tracing and Remote Execution

### Purpose

Trace a model with nnsight, read and save intermediate values, and explain how local tracing differs from remote execution through NDIF.

### Main Sequence

1. Define an nnsight model wrapper and a tracing context.
2. Show the verified current `trace` and invocation structure and read exact intermediate outputs.
3. Use `.save()` or the current documented equivalent and explain deferred evaluation.
4. Distinguish reading a value from assigning a replacement without teaching activation patching.
5. Explain NDIF remote execution, sessions, and the fact that source code and inputs leave the local machine. Never include credentials or real endpoints.
6. Compare local and remote execution requirements and failure modes.
7. Close with exercises and a scoped vocabulary.

### Verification

Use current nnsight and NDIF documentation. Do not execute remote jobs or include authentication details. Mark any unexecuted remote example clearly.

### Sources

FiottoKaufman2024 and current official nnsight and NDIF documentation.

## Section 2.4: Pretrained Dictionaries in SAELens and Neuronpedia

### Purpose

Explain what a pretrained sparse autoencoder dictionary contains and how SAELens and Neuronpedia support inspection of its features and reconstructions.

### Main Sequence

1. Define a sparse autoencoder, encoder, decoder, feature activation, and reconstruction.
2. Show the encode–activate–decode path with a small numerical example rather than a large model download.
3. Locate and load a pretrained dictionary using current SAELens conventions, with an unexecuted path marked if assets are unavailable.
4. Inspect reconstruction error and sparsity separately and avoid treating feature IDs as semantic labels.
5. Use Neuronpedia to inspect documented feature examples and distinguish displayed evidence from an interpretation.
6. Record dictionary release, layer, hook point, and source identifiers needed for reproducibility.
7. Close with exercises and a scoped vocabulary.

### Verification

Use current SAELens and Neuronpedia documentation. Do not download model weights or invent feature examples. Any numerical SAE example must be a labeled toy calculation.

### Sources

SAELens, Neuronpedia, and FiottoKaufman2024.

## Section 2.5: Reproducible Experiments with Pinned Versions, Seeds and Numerical Tolerances

### Purpose

Make a small model-inspection experiment reproducible across runs and environments without claiming perfect determinism where the platform does not guarantee it.

### Main Sequence

1. Record package versions, Python version, operating system, device, dtype, model identifier, weights revision, and source revision.
2. Set Python, NumPy, and PyTorch seeds and explain which random operations they do and do not control.
3. Distinguish deterministic algorithm settings from hardware-dependent numerical differences.
4. Compare floating-point results with explicit absolute and relative tolerances and explain why exact equality is sometimes the wrong test.
5. Save an experiment manifest and raw outputs before analysis.
6. Execute a small reproducibility check and record the result, including any platform limitation.
7. Close with exercises and a scoped vocabulary.

### Verification

Use local Python and PyTorch runs only. Include actual assertions and distinguish verified behavior from documentation guidance.

### Sources

TransformerLens2026a, FiottoKaufman2024, and current official PyTorch reproducibility documentation.

## Chapter Integration Checks

All code must be syntactically valid and use verified current APIs. Executed examples must have assertions. Unexecuted examples must state why. No credentials, downloads, fabricated cache entries, or unsupported semantic claims are allowed. Equation and figure numbering must continue across sections, and every link must resolve.
