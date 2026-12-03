# Noun Chunks, Lemmas and the Dependency Tree

Source: https://spacy.io/usage/linguistic-features

## Noun chunks
> "Noun chunks are 'base noun phrases' – flat phrases that have a noun as their head. You can think of noun chunks as a noun plus the words describing the noun – for example, 'the lavish green grass' or 'the world's largest tech fund'. To get the noun chunks in a document, simply iterate over `Doc.noun_chunks`."

```python
doc = nlp("Autonomous cars shift insurance liability toward manufacturers")
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
# Autonomous cars | cars | nsubj | shift
# insurance liability | liability | dobj | shift
# manufacturers | manufacturers | pobj | toward
```
Project use: noun chunks in descriptions ("data visualization tools", "relational databases", "customer service experience") are candidate **topic/skill phrases**. Strip leading determiners and pronouns, lemmatize, then count with NLTK `FreqDist`.

## Lemmatization (v3)
> "spaCy provides two pipeline components for lemmatization: 1. The `Lemmatizer` component provides lookup and rule-based lemmatization methods ... 2. The `EditTreeLemmatizer` component provides a trainable lemmatizer."

```python
nlp = spacy.load("en_core_web_sm")
lemmatizer = nlp.get_pipe("lemmatizer")
print(lemmatizer.mode)  # 'rule'
doc = nlp("I was reading the paper.")
print([token.lemma_ for token in doc])
# ['I', 'be', 'read', 'the', 'paper', '.']
```
The English rule lemmatizer depends on POS tags, so it needs `tagger` + `attribute_ruler`.

## Navigating the parse tree
> "spaCy uses the terms **head** and **child** to describe the words connected by a single arc in the dependency tree. The term **dep** is used for the arc label, which describes the type of syntactic relation that connects the child to the head."

```python
for token in doc:
    print(token.text, token.dep_, token.head.text, token.head.pos_,
          [child for child in token.children])
```
Other useful attributes: `token.lefts`, `token.rights`, `token.subtree`, `token.ancestors` and `token.conjuncts` (coordinated items, e.g. "pay **and** benefits").

## Project patterns for job postings (docs/02-spacy.md §2.5)
- **Skills in context:** a head noun in {experience, proficiency, knowledge, familiarity, expertise} → `prep` child (with/in/of) → `pobj`. Expand the `pobj` with `token.conjuncts` ("experience with **Python**, **SQL** and **Tableau**").
- **Required vs. preferred:** check the sentence for "required"/"must" vs. "preferred"/"nice to have"/"a plus".
- Keep the original case of tech tokens (`C++`, `R`, `Go`). Only lemmatize tokens that are not in the skill vocabulary.
- Dependency label set for `en_core_web_sm` is listed in [en-core-web-sm.md](en-core-web-sm.md) source (ClearNLP labels: `amod`, `acomp`, `nsubj`, `dobj`, `pobj`, `prep`, `conj`, `compound`, …).
