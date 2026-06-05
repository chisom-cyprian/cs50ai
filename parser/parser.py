import nltk
import sys

TERMINALS = """
Adj -> "country" | "dreadful" | "enigmatical" | "little" | "moist" | "red"
Adv -> "down" | "here" | "never"
Conj -> "and" | "until"
Det -> "a" | "an" | "his" | "my" | "the"
N -> "armchair" | "companion" | "day" | "door" | "hand" | "he" | "himself"
N -> "holmes" | "home" | "i" | "mess" | "paint" | "palm" | "pipe" | "she"
N -> "smile" | "thursday" | "walk" | "we" | "word"
P -> "at" | "before" | "in" | "of" | "on" | "to"
V -> "arrived" | "came" | "chuckled" | "had" | "lit" | "said" | "sat"
V -> "smiled" | "tell" | "were"
"""

NONTERMINALS = """
S -> NP VP | S Conj S | S Conj VP

# NP: noun phrase — a noun alone, determiner + noun,
# determiner + adjective(s) + noun, or NP extended with a prepositional phrase
NP -> N | Det N | Det AP N | NP PP | Det N PP

# VP: verb phrase — verb alone, verb + NP, verb + PP,
# verb + NP + PP, or VP modified by an adverb or conjoined with another VP
VP -> V | V NP | V NP PP | V PP | VP Adv | Adv VP | VP Conj VP

# AP: adjective phrase — one adjective or multiple stacked adjectives
AP -> Adj | Adj AP

# PP: prepositional phrase — preposition followed by a noun phrase
PP -> P NP
"""

grammar = nltk.CFG.fromstring(NONTERMINALS + TERMINALS)
parser = nltk.ChartParser(grammar)


def main():

   # If filename specified, read sentence from file
   if len(sys.argv) == 2:
       with open(sys.argv[1]) as f:
           s = f.read()

   # Otherwise, get sentence as input
   else:
       s = input("Sentence: ")

   # Convert input into list of words
   s = preprocess(s)

   # Attempt to parse sentence
   try:
       trees = list(parser.parse(s))
   except ValueError as e:
       print(e)
       return
   if not trees:
       print("Could not parse sentence.")
       return

   # Print each tree with noun phrase chunks
   for tree in trees:
       tree.pretty_print()

       print("Noun Phrase Chunks")
       for np in np_chunk(tree):
           print(" ".join(np.flatten()))


def preprocess(sentence):
   """
   Convert `sentence` to a list of its words.
   Pre-process sentence by converting all characters to lowercase
   and removing any word that does not contain at least one alphabetic
   character.
   """
   # Tokenize the sentence and convert all tokens to lowercase
   words = nltk.word_tokenize(sentence.lower())

   # Keep only tokens that contain at least one alphabetic character
   # This filters out punctuation like "." or "," and numbers like "28"
   return [w for w in words if any(c.isalpha() for c in w)]


def np_chunk(tree):
   """
   Return a list of all noun phrase chunks in the sentence tree.
   A noun phrase chunk is defined as any subtree of the sentence
   whose label is "NP" that does not itself contain any other
   noun phrases as subtrees.
   """
   chunks = []

   # Traverse every subtree in the parse tree
   for subtree in tree.subtrees():

       # Only consider subtrees labelled as noun phrases
       if subtree.label() == "NP":

           # Check whether this NP contains another NP as a subtree
           # (excluding itself) — if so, it is not a "chunk"
           has_np_child = any(
               child.label() == "NP"
               for child in subtree.subtrees()
               if child != subtree
           )

           # Only add NPs that don't contain other NPs inside them
           if not has_np_child:
               chunks.append(subtree)

   return chunks


if __name__ == "__main__":
   main()