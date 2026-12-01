# The Transformer Language Model

## Chapter Purpose

Chapter 1 builds a decoder-only transformer language model from text to next-token probabilities. Each section adds one computational idea and uses it immediately in a small exact example. The chapter gives the reader enough machinery to inspect a forward pass without treating attention, feed-forward layers, residual connections, or decoding as a single black box.

Section 1.1 establishes the shared conventions. Text becomes token IDs, an embedding matrix maps IDs to vectors, and an unembedding matrix maps a hidden state to logits. Softmax converts logits to a probability distribution. The toy vocabulary has five tokens and the embedding dimension is two.

## Shared Editorial Contract

Every section follows these rules:

- Open with a linked Contents block and five to seven meaningful subsections.
- Define every object and symbol before use. Later sections cite earlier definitions rather than repeat them.
- Use connected, concrete prose with varied sentence length. Avoid abstractions without an anchor, filler, taglines, and secondary decorative labels.
- Give each important computation exact numbers and verify those numbers with Python.
- Number every display equation and give meaningful IDs to referenced equations.
- Cite equations, examples, definitions, and tables explicitly in exercises. Do not substitute a figure reference for the intended mathematical object.
- Use original figures only when they clarify a computation. Use sharp geometry, legible labels, and no taglines or decorative sublabels.
- End with graded exercises and a vocabulary table limited to terms formally introduced in the section. Use only notation introduced there.
- Cite the section's assigned sources inline and report every required bibliography entry for integration.
- Do not use concepts assigned to later chapters, such as attention-pattern interpretation, probing, or circuit analysis.

## Section 1.1: Tokens, Embedding and Unembedding

Status: complete draft.

The section defines tokens, token IDs, embedding, hidden states, unembedding, logits, and probability distributions. A five-token, two-dimensional toy model carries every calculation. Four figures support tokenization, embedding lookup, unembedding, and softmax. The vocabulary table contains only the terms emphasized in the section.

## Section 1.2: Attention Heads and Causal Masking

### Purpose

Show how one attention head lets a position combine vectors from allowed earlier positions. Show how causal masking prevents a position from reading later positions. Extend one head to several heads without assigning unsupported semantic roles to them.

### Dependencies

Use the sequence matrix, dot product, softmax, and hidden state from Section 1.1. Do not redefine tokenization, embedding, probability distributions, or linear transformations.

### Main Sequence

1. Begin with the three embedded positions from Section 1.1 and the question of what information the final position needs.
2. Define queries, keys, and values as vectors produced from an input vector by learned matrices. Use identity matrices in the worked example to keep the arithmetic small.
3. Define attention scores as query–key dot products. Compute the complete 3-by-3 score matrix.
4. Define the causal mask and show which entries it removes. Distinguish masking from deleting tokens or changing their embeddings.
5. Normalize each allowed row with the established softmax function. Compute attention weights exactly enough to check them with Python.
6. Form each output as a weighted sum of value vectors. Distinguish the output of a head from attention weights.
7. Define an attention head and multi-head attention as parallel computations with separate learned matrices. Show concatenation and the output projection at a high level with exact shapes.
8. Close with exercises and the section vocabulary.

### Worked Example

Use three positions and two-dimensional queries, keys, and values. Choose identity query, key, and value matrices. Compute scores for all positions, apply the causal mask, and calculate at least one output vector in full. Use a second head only to demonstrate independent projections and output shapes.

### Figures

Use one causal score-and-mask figure with a lower-triangular structure and one output-composition figure. Keep labels large and avoid a generic transformer pipeline.

### Exercises

- Recompute one masked row and its output vector with exact equation references.
- Explain why masking future scores does not change earlier input embeddings.
- Compute the output shape for a small multi-head example.

### Sources

Vaswani2017, Phuong2022, Radford2019, and Elhage2021.

## Section 1.3: MLP Blocks and Layer Normalisation

### Purpose

Show the computation performed independently at each position by a feed-forward block. Show how layer normalisation standardizes a vector before learned scale and offset parameters.

### Dependencies

Use vectors, matrices, linear transformations, hidden states, and parameters from Section 1.1. Use attention output from Section 1.2 as possible block input, but do not review attention calculations.

### Main Sequence

1. Define a position-wise feed-forward network as a function applied independently to every position.
2. Define the first linear map, a nonlinear activation, and the second linear map. Use ReLU for an exact toy calculation and note that architectures can choose other activations.
3. Compute one two- or three-component hidden vector through the block. Verify every intermediate vector with Python.
4. Define layer normalisation through the mean and variance of one vector's components. Introduce the small numerical-stability constant and learned scale and offset parameters.
5. Normalize one vector exactly and then apply scale and offset. Distinguish layer normalisation from softmax and from normalisation into a probability distribution.
6. Show the MLP and layer-normalisation operations as functions with exact input and output shapes, without introducing the residual-stream interpretation before Section 1.4.
7. Close with exercises and the section vocabulary.

### Worked Example

Use a small input vector, explicit first and second matrices, and ReLU. For layer normalisation, use a vector with an integer mean and a simple variance. Keep scale and offset exact.

### Figures

Use one position-wise computation figure and one mean-and-variance figure. Do not use decorative labels or unsupported claims about what an MLP stores.

### Exercises

- Compute an MLP output with exact matrix references.
- Compute a mean, variance, and normalized vector with exact equation references.
- Explain why layer normalisation does not produce probabilities.

### Sources

Vaswani2017, Phuong2022, and Elhage2021.

## Section 1.4: The Residual Stream View of a Transformer

### Purpose

Represent the transformer as a sequence of vector states that attention and MLP blocks read and update by addition. Give the reader a precise way to describe direct and indirect paths through the network.

### Dependencies

Use embedding and unembedding from Section 1.1, attention output from Section 1.2, and MLP output from Section 1.3. Do not recompute their internals.

### Main Sequence

1. Define a residual connection as the update from an input vector to the sum of that vector and a computed update.
2. Define the residual stream as the sequence of states produced by successive residual connections at one position.
3. Show the direct path from the embedding to the unembedding and explain why later blocks can add to it without replacing it.
4. Add one attention update and one MLP update to an exact initial vector. Track every intermediate state with Python.
5. Distinguish the residual stream from the output of any single block and from the residual vector of another position.
6. Describe the unembedding as a read from the final residual state. Avoid claims about circuits or causal evidence, which belong to later chapters.
7. Close with exercises and the section vocabulary.

### Worked Example

Start with a small embedded vector, add an attention update, add an MLP update, and unembed the final state. Use different numbers from Section 1.1 while preserving the same dimensions and operations.

### Figures

Use one vertical sequence of residual states with labelled additions and a separate direct path from embedding to unembedding. Use no taglines.

### Exercises

- Compute two successive residual states with exact equation references.
- Identify the direct path in a small residual-stream diagram.
- Explain why the final residual state is not identical to the output of the last block.

### Sources

Elhage2021, Vaswani2017, and Phuong2022.

## Section 1.5: Training Objective, Sampling and Chat Templates

### Purpose

Connect next-token distributions to parameter learning and text generation. Show how the same model computes a training loss and produces text, then show how a chat template represents roles as text.

### Dependencies

Use probability distributions and parameters from Section 1.1 and the final residual state from Section 1.4. Do not introduce optimization algorithms or circuit interpretations.

### Main Sequence

1. Define the target token as the token that actually follows a context in the training text.
2. Define negative log-likelihood as the negative logarithm of the probability assigned to that target. Compute one loss exactly and explain the effect of increasing target probability.
3. Define teacher forcing as using the observed previous token at every position. Sum the losses for a short sequence with Python.
4. Define greedy decoding as selecting the token with the highest probability and sampling as drawing a token from the distribution.
5. Define temperature as a positive divisor of logits before softmax. Compare distributions for two exact temperatures.
6. Define nucleus sampling as restriction to the smallest highest-probability set whose total probability reaches a chosen threshold, followed by renormalisation. Use a small exact example if space permits.
7. Define a chat template as a convention for representing roles and message boundaries in text. Use an explicitly toy template with role markers and make clear that the model still performs next-token computation.
8. Close with exercises and the section vocabulary.

### Worked Example

Reuse one small next-token distribution. Compute negative log-likelihood for two candidate targets, compare greedy and temperature-adjusted distributions, and show one chat-formatted string with its token boundaries marked.

### Figures

Use one target-probability-to-loss figure and one temperature-comparison figure. Avoid conversation bubbles, decorative labels, and claims about model intentions.

### Exercises

- Compute loss from an exact target probability.
- Compute a temperature-adjusted distribution with an exact equation reference.
- Identify the role markers and message boundaries in the toy chat template.

### Sources

Radford2019, Holtzman2019, Vaswani2017, Phuong2022, and Elhage2021.

## Chapter Integration Checks

The complete chapter must build as one PDF and as linked web sections. Equation and figure numbers must continue across sections. Every cross-reference must resolve, and no section may use a concept introduced in a later section. Every numeric example must pass a Python verification. The chapter opening, contents links, publisher front matter, exercises, vocabulary tables, and references must use the established Atlas structure.
