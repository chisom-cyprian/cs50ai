# Attention Analysis

## Layer 3, Head 10 — Next-word attention
Each token attends strongly to the token that immediately follows it.
This suggests the head has learned sequential/positional relationships.

Example 1: "Then I picked up a [MASK] from the table."
"then" attends to "i", "picked" attends to "up", and so on.

Example 2: "She [MASK] the book on the shelf."
Each word attends to the word that comes right after it.

## Layer 6, Head 2 — Determiner-noun attention
Determiners like "the", "a", and "an" attend strongly to the noun they precede.
This suggests the head has learned determiner-noun relationships.

Example 1: "The [MASK] sat on the mat."
"the" attends strongly to "[MASK]" (the noun it modifies).

Example 2: "He found a [MASK] in his pocket."
"a" attends strongly to "[MASK]", the noun it introduces.