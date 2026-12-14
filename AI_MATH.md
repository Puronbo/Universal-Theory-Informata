# AI Is Math and Math Is AI

> **Source:** the instruction "AI is math and math is AI" (2026-12-09).
> **Status:** the slogan is split into one exact finite core and one
> interpretive stance. Finite agents, finite hypothesis classes, finite proof
> search, and finite game trees are ordinary mathematical objects; calling that
> shared structure "AI" or "mathematics" is a choice of vocabulary, not a proved
> identity.

## 1. The claim, split in two

The sentence can be read in two ways.

1. **Exact reading.** A deterministic agent with finitely many states and
   actions is a function on finite sets. A finite learner searches a finite
   class of such functions. A proof is a finite sequence checked by a finite
   procedure, and finding one is a finite search; semantic entailment is a
   finite truth-table check. A finite game tree is valued by structural
   recursion, and its pure strategies are a finite product. These are
   mathematical statements about finite objects.
2. **Interpretive reading.** "AI" and "mathematics" name the same activity of
   finite symbol manipulation. This is a stance about vocabulary and emphasis,
   not a theorem that the two words are synonyms in every context.

Only the first reading is asserted here. Everything below is a statement about
finite functions, finite search, and checked derivations.

## 2. An agent is a finite function

Let \(S\) be a finite set of states and \(A\) a finite set of actions. A
deterministic policy is a function

\[
\pi:S\to A .
\]

There is no further structure in the definition, so the number of such policies
is

\[
|A|^{|S|}.
\]

`FiniteAgent` stores \(\pi\) as a finite table and `agent_count(|S|,|A|)`
returns the count. When \(S=A\), two policies compose:

\[
(\pi\circ\sigma)(s)=\pi(\sigma(s)).
\]

`FiniteAgent.compose` implements this, and composition is associative because
function composition is associative. An agent is therefore a finite
mathematical object with no hidden ingredient.

A program is another finite function. Over an alphabet of \(k\) symbols, the
programs of length \(n\) are the functions

\[
\{1,\dots,n\}\to\{1,\dots,k\},
\]

so there are \(k^n\) of them. `program_count(k, n)` returns that number, with
the empty program counted once. A program is a finite string, and a fixed
interpreter is a finite procedure on such strings.

The module also supplies a small interpreter. `Instruction` names one of five
opcodes (`push`, `load`, `add`, `mul`, `halt`) and `run_program` executes the
sequence on a stack with an integer input. Each step reads one instruction and
updates a finite stack, so a bounded run is a deterministic finite computation.
A program therefore denotes a partial function from integers to integers; the
interpreter is one more finite function on finite data.

### 2.1 A machine is a finite transition function

A deterministic finite automaton is another finite function. With \(n\) states,
a \(k\)-symbol alphabet, transition \(\delta:Q\times\Sigma\to Q\), start
\(q_0\), and accepting set \(F\subseteq Q\), every component is finite. The
number of transition tables is

\[
n^{nk},
\]

and with a fixed start state there are

\[
n^{nk}\cdot 2^n
\]

automata, because any subset may be accepting. `transition_count` and
`automaton_count` return these counts; `automaton_count` also counts the \(n\)
possible start states. Tests enumerate every automaton on one and two states and
match the formula exactly. The Lean mirror proves the fixed-start count as
`card_automata`.

`FiniteAutomaton.run` folds \(\delta\) over a word, and `accepts` tests whether
the final state is accepting. Running a concatenation runs the pieces in order;
Lean records this as `runTable_append`.

The finite language invariants are also checked:

- `reachable_states` computes the states reachable from the start by breadth-first
  search.
- `distinguishing_word(p, q)` runs the product automaton of the machine with
  itself and returns a shortest word that separates two states, or `None`. The
  product has at most \(n^2\) pairs, so the search terminates.
- `nerode_state_count` counts the Myhill-Nerode classes of reachable states, and
  `is_minimal` checks that every state is reachable and no two are equivalent.
- `accepted_words_of_length(n)` counts accepted words of length \(n\) exactly by
  dynamic programming, for \(n\le\) `MAX_WORD_LENGTH`.

`minimize_automaton` constructs the quotient. It keeps only reachable states,
merges Myhill-Nerode equivalent states, and returns a total deterministic
automaton with exactly `nerode_state_count` states. Tests check that it accepts
the same words as the original for all words up to a fixed length, that a
second pass reaches the same size, and that no unreachable or equivalent states
remain. The Lean mirror proves that the quotient has at most \(n\) states
(`natCard_nerode_quotient_le`); the partition refinement itself is checked in
Python.

The language algebra is closed under complement and the reachable product:
`complement_automaton` swaps accepting and non-accepting states, while
`union_automata`, `intersection_automata`, `difference_automata`, and
`symmetric_difference_automata` build the reachable product and accept by the
corresponding Boolean combination. A product is rejected if the alphabets
differ or if it would exceed `MAX_AUTOMATON_STATES` reachable pairs. Tests
enumerate all words up to a fixed length and compare each construction to the
Boolean combination of the inputs. Lean records complement acceptance as
`accepts_compl`; the product constructions are checked in Python.

`transition_monoid` collects the transformations of the state set induced by
input words. It starts from the identity of the empty word and closes under
composition with the alphabet's transformations, so it is the monoid generated
by the transition table. Transformations are tuples of state indices, and the
search stops with an error above `MAX_TRANSITION_MONOID_SIZE`. Tests check that
the result is closed under composition, that every element is realized by a
word, and its exact size on small machines. Lean proves that the submonoid
generated by any set of transformations on `n` states has at most \(n^n\)
elements (`natCard_generated_submonoid_le`). For the supplied machine this is
the transition monoid; it is the syntactic monoid of the language only when the
machine is minimal.

`equivalent_automata` decides language equality: a word drives both machines to
a reachable pair of states, so the languages agree exactly when the two
accepting predicates agree on every reachable pair. `distinguishing_word_between`
returns a shortest word accepted by exactly one machine, or `None` when the
languages are equal; the breadth-first order over pairs makes the witness
shortest. Both are rejected if the alphabets differ or if more than
`MAX_AUTOMATON_STATES` pairs are reachable. Tests compare the decision with
exhaustive word enumeration, check that the witness separates the machines and
that no shorter word does, and confirm that redundant states do not create
false differences. Lean proves that the reachable pairs form a subset of
`Fin n × Fin m`, so there are at most \(n\cdot m\) of them
(`natCard_pair_subset_le`).

`syntactic_monoid` minimizes first and then computes the transition monoid, so
it returns the syntactic monoid of the language rather than of an arbitrary
presentation. Language equality therefore implies an isomorphism between the
returned monoids: their cardinalities agree, while the index tuples depend on
the minimal machine's state order. A machine with padding can have a strictly
larger transition monoid and still the same syntactic monoid. Tests check the
two-element monoid of the parity language, the trivial monoid of the empty
language, and the padded-machine contrast. Lean proves that a machine with
\(m \le n\) states has a transition monoid of at most \(n^n\) elements
(`natCard_syntactic_monoid_le`), which places the quotient inside the original
machine's state bound.

`derivative_automaton` returns the derivative of the language by a word: it
keeps the transition table and accepting set and moves the start state to the
one reached by the word, so it accepts exactly the suffixes of accepted words.
Tests check acceptance against concatenation over all short suffixes, that the
empty word changes nothing, that two derivatives equal the derivative by the
concatenation, and that a minimal machine stays minimal. Lean proves the
underlying identity, `accepts_run_append`: accepting a suffix after a prefix
run is accepting the concatenation.

The model is deliberately narrow: deterministic automata only, with at most
`MAX_AUTOMATON_STATES` states and `MAX_AUTOMATON_SYMBOLS` symbols. Nondeterminism,
\(\varepsilon\)-moves, and infinite words are not covered.

### 2.2 A transducer emits while it moves

A deterministic Mealy machine adds an output alphabet. It is a pair of finite
functions

\[
\delta:Q\times\Sigma\to Q,\qquad \lambda:Q\times\Sigma\to\Gamma,
\]

together with a start state \(q_0\), where \(\Gamma\) is the finite output
alphabet. With \(n\) states, \(k\) inputs, and \(m\) outputs, one combined table
maps each of the \(nk\) state–input pairs to one of the \(nm\) next-state–output
pairs, so there are

\[
(nm)^{nk}
\]

tables and

\[
n\,(nm)^{nk}
\]

machines with a fixed start state. `mealy_table_count` and `mealy_count`
return these counts, and tests enumerate every combined table on one and two
states and match the formula. The Lean mirror proves the table and fixed-start
counts as `card_mealy_tables` and `card_mealy_machines`.

`MealyMachine.run` reads a word and emits one output symbol per input symbol;
`state_after` returns only the final state, and `compose` builds the cascade
`second ∘ first` by pairing the two state sets. The output word has the same
length as the input word, which Lean records as
`runMealy_output_length`.

A deterministic Moore machine instead labels states rather than transitions. It
is a finite transition table together with a finite output table

\[
\delta:Q\times\Sigma\to Q,\qquad \lambda:Q\to\Gamma,
\]

so with \(n\) states, \(k\) inputs, and \(m\) outputs there are

\[
n^{nk}\,m^{n}
\]

tables and

\[
n\,\bigl(n^{nk}\,m^{n}\bigr)
\]

machines with a fixed start state. `moore_table_count` and `moore_count` return
these counts, and tests enumerate every table on one and two states and match
the formula. `MooreMachine.run` emits the start state's output and then one
output per state reached, so a run is one symbol longer than its input;
`compose` again pairs the state sets, and the composed output is read from the
second machine's state. Lean proves the counts as `card_moore_tables` and
`card_moore_machines`, and the run length as `runMoore_output_length`.

The transducer model is likewise narrow: deterministic, total, synchronous
Mealy and Moore machines on finite words, with the same size caps as the
automaton. It does not cover partial transition tables, asynchronous outputs, or
nondeterministic transducers.

## 3. Learning is a finite search

A Boolean hypothesis on \(n\) features is a function

\[
h:\{0,1\}^n\to\{0,1\}.
\]

It is determined by a truth table with \(2^n\) entries, so the class contains

\[
2^{2^n}
\]

functions. `truth_table(i, n)` enumerates them and `hypothesis_count(n)`
returns the size. The implementation caps \(n\) at `MAX_FEATURES = 4` so the
scan stays small; the counting formula itself is general.

A finite data set is a list of pairs \((x,y)\) with \(x\in\{0,1\}^n\) and
\(y\in\{0,1\}\). A hypothesis is consistent when \(h(x)=y\) for every sample.
`learn_hypothesis(n, samples)` scans the finite class and returns the first
consistent table, or `None` if the labels contradict every function in the
class.

For example, the four samples of XOR on two features are consistent with a
truth table in the class, and the learner returns one. Two samples that assign
both labels to the same input are inconsistent, and the learner returns `None`.
Learning, in this finite setting, is search over a finite set of functions.

### 3.1 The limit of the finite class

The set of all consistent tables is the version space.
`version_space(n, samples)` returns it, and `predictions_at(space, x)` returns
the distinct predictions on an input \(x\). If both `False` and `True` occur,
the data do not determine the output; `unanimous_prediction` returns a value
only when every survivor agrees. After a single sample on two features, the
space still has 8 tables, and on an unseen input both labels occur. This is the
exact reason the module does not claim generalization beyond the finite class:
consistency with samples leaves a set of functions, not a unique answer.

### 3.2 The finite-class error bound

The version space is the exact object; the standard bound is its quantitative
shadow. If a hypothesis has true error \(\epsilon\), independent samples miss
that error with probability \((1-\epsilon)^m\) after \(m\) draws. Over a class
of \(H\) functions, the union bound gives

\[
\Pr[\text{some } \epsilon\text{-bad member survives}] \le H(1-\epsilon)^m .
\]

`agreement_probability(error, m)` returns \((1-\epsilon)^m\) and
`union_bound(H, error, m)` returns the capped product. Setting the bound equal
to a confidence budget \(\delta\) and using \((1-\epsilon)^m\le e^{-\epsilon m}\)
yields the familiar sample complexity

\[
m \ge \frac{\log H + \log(1/\delta)}{\epsilon}.
\]

`generalization_bound(H, m, delta)` returns
\((\log H+\log(1/\delta))/m\) capped at 1, and
`sample_complexity(H, epsilon, delta)` returns the ceiling of the right-hand
side. For \(H=16\), \(\epsilon=0.1\), \(\delta=0.05\), this is 58 samples. The
bound assumes independent samples, a finite class, and a consistent survivor;
those are the standard conditions, stated here as assumptions rather than
proved. It bounds generalization within the finite class — it does not make the
class the truth.

### 3.3 Halving makes at most \(2^n\) mistakes

The same counting gives an exact mistake bound. The halving learner keeps the
version space \(V\) and predicts the label held by a majority of \(V\),
breaking a tie as `False`. If the prediction is wrong, every hypothesis in
\(V\) that agreed with it is eliminated. That eliminated set has at least
\(|V|/2\) members, so the survivor set has at most \(|V|/2\). Each mistake
therefore at least halves the space.

The class has \(H=2^{2^n}\) members, so at most \(\log_2 H=2^n\) mistakes can
occur. `halving_mistake_bound(n)` returns \(2^n\), and
`halving_run(n, target, queries)` records a deterministic run:
`majority_prediction` gives the vote, a mistake filters the space, and the
result exposes `predictions`, `mistakes`, and the surviving `version_space`.
The target itself is never eliminated, because it agrees with every label the
learner is shown. Note the guarantee is about mistakes, not identification: if
the learner is never wrong, the space does not shrink at all.

### 3.4 The bound is tight

A matching lower bound needs an adversary. `adversary_run(n, queries)` keeps
the same version space and predicts by majority, but on a fresh input it
reveals the opposite label. The answer is always consistent, because any
partial labeling of the inputs extends to a full truth table. The learner is
therefore wrong every time the input is new, and right on a repeated input.

If the queries cover all \(2^n\) inputs, the adversary forces exactly \(2^n\)
mistakes. The surviving space is the single table built from those answers, and
that table is returned as `target`. So \(2^n\) is not slack for the full
truth-table class: when the adversary chooses the instances, it is reached.
This is a statement about the chosen query sequence, not a claim that every
learner fails on every sequence.

### 3.5 Exactly \(2^n\) samples identify a table

The version space also gives an exact sample count. There are \(2^n\) inputs,
and revealing the label of one input removes exactly half of the consistent
class. After \(m\) distinct revealed inputs, the number of survivors is

\[
2^{\,2^n-m},
\]

returned by `remaining_hypotheses(n, m)`. At \(m=2^n\) the count is 1, so
`identification_samples(n)` samples — one per input — pin the table uniquely;
with \(m<2^n\) at least two tables remain. The tests check this against
`version_space` for every target on one, two, and three features.

This is a different quantity from the mistake bound. Mistakes measure wrong
predictions during a run; samples measure revealed labels. A cooperative
teacher can identify the table with \(2^n\) labels, while the halving learner
may need fewer than \(2^n\) mistakes and still not identify it.

### 3.6 The learner is a finite-state process

A version space is a subset of the truth-table class, and the update that
reveals one input replaces it by `filter_space(space, x, y)`. The learner's
entire memory is therefore a subset of a finite set: a deterministic
finite-state process whose next state depends only on the current space and the
revealed pair.

Not every subset is reachable. Each of the \(2^n\) inputs is either
unrevealed, revealed `False`, or revealed `True`. A partial labeling determines
a unique version space, and distinct partial labelings determine distinct
spaces, because the space identifies which inputs are fixed and to what value.
Hence the reachable states are exactly the `3 ** (2**n)` partial Boolean
labelings, returned by `reachable_state_count(n)`. The tests enumerate all of
them for one and two features.

For \(n=2\) there are \(2^4=16\) tables but \(3^4=81\) reachable spaces. The
state set is finite and larger than the class. This is the concrete link
between §2 and §3: the learner's state is a finite object, and its update is a
finite operation. The transition also depends on the label supplied by the
environment, so the learner is a finite-state transducer, not a bare function
on states.

### 3.7 Capacity is finite: shattering and VC dimension

The class sizes above count hypotheses. A second finite measure counts how many
inputs a class can distinguish. A class *shatters* a set \(S\) of inputs when
every Boolean labeling of \(S\) is realized by some member. `shatters` checks
this by computing the class's distinct restrictions to \(S\); the number of
restrictions is `growth_function`. The Vapnik-Chervonenkis dimension `vc_dimension`
is the size of the largest shattered set. The search is finite and monotone:
shattering is downward closed, so once no set of a given size is shattered no
larger set can be.

Two exact facts are checked:

- If a class shatters \(S\), then \(|C| \ge 2^{|S|}\), because the \(2^{|S|}\)
  labelings must be realized by distinct hypotheses (`card_le_of_shatters` in
  Lean).
- The full truth-table class on \(n\) features shatters every set of inputs, so
  `vc_dimension_full(n) == 2**n` (`shatters_univ` in Lean).

The Sauer-Shelah bound `sauer_shelah_bound(m, d)` returns
\(\sum_{i=0}^{\min(d,m)} \binom{m}{i}\). Tests check the bound against the
enumerated growth of small classes. This is a bound on distinct restrictions,
not a claim that the learner generalizes; it is the combinatorial half of the
usual VC argument, stated without the probability.

The Lean mirror is exact: `Shatters`, `card_le_of_shatters`, `shatters_univ`,
and `shatters_mono`. It does not formalize the Sauer-Shelah inequality itself;
the Python tests check the bound on finite classes and the document keeps that
gap visible.

## 4. Mathematics is a finite search whose output is checkable

Fix a propositional language with variables and implication. A formula is a
finite tree:

\[
A,\qquad A\to B .
\]

`prop_variable` and `prop_implication` build formulas, and `is_formula` checks
the grammar.

Modus ponens is the step

\[
\frac{A\qquad A\to B}{B}.
\]

`modus_ponens(A, A→B, B)` recognizes it in either argument order. A derivation
from a finite basis is a finite list in which every line is a basis formula or
follows from two earlier lines by modus ponens. `check_derivation(basis, steps)`
checks exactly that, line by line.

`derive(basis, target, max_steps)` is a finite forward-chaining search: it
closes the basis under modus ponens until the target appears or the line budget
is exhausted. A returned `Derivation` verifies its own steps, so the search
cannot return an unchecked proof. Searching and checking are both finite
procedures on finite objects.

This is the exact content of "doing mathematics is an AI problem" in the
present setting: proof search is a search agent, and the checker is a
mathematical function.

### 4.1 The proof universe is finite

Every modus-ponens conclusion is the right-hand side of an implication that is
already present, so it is a subformula of a basis formula. No derivation ever
leaves the finite set `formula_universe(basis)` of all subformulas.

`subformulas(f)` collects the subformulas of one formula, `formula_universe`
unions them over the basis, and `closure(basis)` iterates the rule to its least
fixed point. `is_closed` checks the fixed-point property directly. Because the
universe is finite, the iteration terminates.

The tests compare `derive(basis, target, max_steps=len(universe))` with
membership in `closure(basis)` for every subformula of a sample basis. They also
check the negative case: `A` is a subformula of `A→B` but is not derivable from
`A→B` alone. The proof-side search space is thus the same kind of object as the
learner's finite class — a finite universe with a least fixed point.

The fixed point can also be reached one round at a time. `modus_ponens_step`
adds exactly the conclusions available from the current set,
`closure_iterates(basis, k)` applies it \(k\) times, and `closure_depth(basis)`
returns the least \(k\) at which the set stops growing. The tests check that
`closure_iterates(basis, closure_depth(basis))` equals `closure(basis)` and that
every earlier round is strictly smaller. Lean proves the corresponding
equivalence: `Formula.derives_iff_mem_iterate` states that a formula is
derivable exactly when it belongs to some finite iterate of `step`. Forward
chaining and the inductive derivability relation are the same relation, so the
bounded search really does enumerate the closure.

### 4.2 Checked derivations are sound

The checker is syntactic. Its semantic counterpart is finite truth-table
entailment. `formula_variables(f)` returns the sorted distinct variables,
`evaluate(f, assignment)` evaluates under a Boolean assignment, and
`entails(basis, target)` enumerates every assignment over the union of the
variables and asks whether every assignment satisfying the basis also satisfies
the target. `is_tautology(f)` is the empty-basis case. The enumeration is
capped at `MAX_ENTAILMENT_VARIABLES` so the check stays finite and explicit.

Soundness is exact and tested exhaustively: for sample bases, every target for
which `derive` returns a checked derivation is also entailed. The converse
fails. From the single premise \(A\), the formula \(A\to A\) is entailed, but
`derive` returns `None`, because modus ponens cannot introduce an implication
that is not already a subformula of the basis. The checker is sound, not
semantically complete.

Lean mirrors the soundness step as `Formula.derives_sound`: if every basis
formula is true under a valuation, every formula derivable by the inductive
`Derives` relation is true under that valuation. The completeness gap is left
as a stated limit, not hidden.

## 5. Planning is a finite backward induction

A finite two-player game with perfect information is a tree: a leaf carries an
integer payoff to Max, and an internal node is tagged Max or Min and has a
nonempty finite list of children. `game_leaf`, `max_node`, and `min_node`
construct these trees.

The value of the game is defined by structural recursion:

\[
V(\text{leaf}(p))=p,\qquad
V(\text{Max}(c_1,\dots,c_k))=\max_i V(c_i),\qquad
V(\text{Min}(c_1,\dots,c_k))=\min_i V(c_i).
\]

`minimax(game)` computes this backward induction, and `optimal_move(game)`
returns the first child index that attains it. Both are total functions on the
finite inductive type of trees.

A pure strategy for Max chooses one child at every Max node, and similarly for
Min. The number of such strategies is the product of the branching factors at
that player's nodes, returned by `max_strategy_count` and
`min_strategy_count`. `strategy_value(game)` enumerates every pair of pure
strategies, resolves the play, and returns

\[
\max_{\sigma}\min_{\tau}\ \text{payoff}(\sigma,\tau).
\]

The standard perfect-information theorem says this equals `minimax(game)`; the
tests check the equality exhaustively on small trees rather than proving the
general theorem here.

Counting is exact. A full binary tree of depth \(d\) has \(2^d\) leaves and
\(2^{d+1}-1\) nodes, and `full_binary_tree(d)` builds one. The tests compare
`game_node_count` and `game_leaf_count` with those formulas for \(d\le 4\);
Lean proves the same two identities for all \(d\).

Planning also has a negative lesson. In the tree with a Max root whose children
are the leaf \(10\) and a Min node over \(0\) and \(100\), the largest leaf is
\(100\) but the value is \(10\). The value is not the largest leaf; it is the
payoff under optimal play.

The model is deliberately narrow: no chance nodes, no simultaneous moves, no
mixed strategies, no infinite horizons, and integer payoffs only. Those
extensions need extra structure and are not claimed here.

## 6. The shared core and the limit

The sections share one shape:

| Setting | Finite object | Finite operation |
|---|---|---|
| Agent | policy \(S\to A\) | composition |
| Program | string \(\{1,\dots,n\}\to\{1,\dots,k\}\) | stack-machine execution |
| Automaton | transition table \(Q\times\Sigma\to Q\) | fold over a word |
| Transducer | Mealy table \(Q\times\Sigma\to Q\times\Gamma\) | emit while folding |
| Learner | truth table | search for consistency |
| Halving learner | version space | majority vote and elimination |
| Adversary | partial labeling | reveal the opposite label |
| Identification | \(m\) labeled inputs | halve the class \(m\) times |
| Learner state | partial labeling | filter by one label |
| Concept class | shattered input set | enumerate restrictions |
| Proof | derivation list | modus-ponens closure |
| Proof universe | subformula set | least fixed point |
| Entailment | Boolean assignment | evaluate basis and target |
| Planner | game tree | backward induction |
| Strategy | pure strategy | max-min over a finite product |

In each row the object is finite and the operation is a finite procedure. That
is the checkable sense in which AI and mathematics meet. The further sentence
"and they are the same thing" is a reading of that shared shape. It is not a
claim that a program is conscious, that mathematics has intentions, or that
every mathematical activity is literally a search. Those are different claims
with different status labels.

## 7. What is claimed

- A deterministic agent on finite sets is a finite function, and there are
  \(|A|^{|S|}\) of them.
- A program of length \(n\) over \(k\) symbols is a finite string, and there
  are \(k^n\) of them.
- A deterministic automaton on \(n\) states and \(k\) symbols is a finite
  transition table; there are \(n^{nk}\) tables and \(n^{nk}\cdot 2^n\)
  automata with a fixed start state.
- Running a word is a finite fold, and running a concatenation is running the
  pieces in order.
- A deterministic Mealy machine on \(n\) states, \(k\) inputs, and \(m\) outputs
  is a finite pair of tables; there are \((nm)^{nk}\) tables and
  \(n\,(nm)^{nk}\) machines with a fixed start state, and its run emits exactly
  one output symbol per input symbol.
- A deterministic Moore machine on \(n\) states, \(k\) inputs, and \(m\) outputs
  is a finite transition table plus a state-label table; there are
  \(n^{nk}\,m^{n}\) tables and \(n^{nk+1}\,m^{n}\) machines with a fixed start
  state, and its run emits one more symbol than its input has symbols.
- A bounded stack-machine run is a deterministic finite computation.
- A Boolean hypothesis on \(n\) features is a truth table, and there are
  \(2^{2^n}\) of them.
- Learning a consistent hypothesis is a finite search over that class.
- The version space is the exact set of consistent hypotheses, and disagreement
  on an unseen input is explicit.
- The finite-class error bound and its sample complexity are the standard
  union-bound statements, with their assumptions stated.
- Halving makes at most \(2^n\) mistakes on \(n\) features, because each mistake
  at least halves the truth-table class.
- The bound is tight: a consistent adversary presenting all \(2^n\) inputs
  forces \(2^n\) mistakes.
- Exactly \(2^n\) distinct labeled samples identify the truth table, and fewer
  leave at least two candidates.
- The learner has exactly \(3^{2^n}\) reachable version spaces, so it is a
  finite-state process.
- Two automaton states are distinguished by a shortest word found in the
  product automaton, and the Myhill-Nerode classes of reachable states are
  counted exactly.
- The minimal deterministic automaton is computable by quotienting the
  reachable states by Myhill-Nerode equivalence, and it has exactly
  `nerode_state_count` states.
- Complement, union, intersection, difference, and symmetric difference of
  finite languages are computed exactly, by swapping accepting states or by the
  reachable product construction.
- The derivative of a finite language by a word is again recognized by a
  deterministic automaton, obtained by moving the start state to the state
  reached by that word.
- The transition monoid of an \(n\)-state automaton is the finite monoid
  generated by the alphabet's state transformations, and it has at most
  \(n^n\) elements.
- The syntactic monoid of a language is the transition monoid of its minimal
  machine, so its cardinality is a language invariant; a padded machine can
  have a larger transition monoid while the syntactic monoid is unchanged.
- Language equality of two automata is decided by checking acceptance agreement
  on the reachable pairs of states, and a shortest distinguishing word is found
  by breadth-first search over those pairs.
- The number of accepted words of each finite length is computed exactly by
  dynamic programming.
- A class that shatters \(m\) inputs has at least \(2^m\) members.
- The full truth-table class shatters every set of inputs, so its VC dimension
  is \(2^n\).
- Shattering is downward closed, and the Sauer-Shelah bound is checked against
  enumerated growth on finite classes.
- A propositional derivation is a finite list checked by a finite procedure.
- Finding a derivation by modus-ponens closure is a finite search.
- The modus-ponens closure stays inside the finite subformula universe, and
  `derive` finds exactly its members within that universe's budget.
- One-step forward chaining, iterated, reaches the closure in
  `closure_depth(basis)` rounds, and derivability is exactly membership in some
  finite iterate of the step (Lean: `Formula.derives_iff_mem_iterate`).
- `entails` is finite truth-table entailment over the union of the variables in
  the basis and the target.
- Every checked derivation is sound: its target is entailed by its basis.
- The proof system is not semantically complete: \(A\to A\) follows from \(A\)
  but is not derivable by the bounded modus-ponens search.
- A finite game tree has finitely many nodes, leaves, and pure strategies.
- Backward induction is total on finite trees, and `optimal_move` attains its
  value.
- A full binary tree of depth \(d\) has \(2^{d+1}-1\) nodes and \(2^d\) leaves.
- On the tested small trees, max-min over pure strategies equals the
  backward-induction value.
- These are standard finite statements, implemented exactly.

## 8. What is not claimed

- That "AI" and "mathematics" are synonyms in every context. The identity is a
  stance about a shared finite core.
- That a finite agent understands, intends, or is conscious.
- That all mathematical reasoning is search. The module covers one checked
  proof system, not mathematics as a whole.
- That the proof system is complete for semantic entailment. It is sound only;
  the gap from \(A\) to \(A\to A\) is explicit.
- That a learner generalizes beyond the finite hypothesis class. Consistency
  with samples is not a guarantee about unseen inputs.
- That the automaton model covers nondeterminism, \(\varepsilon\)-moves,
  infinite words, or minimization beyond the finite state count. It covers
  deterministic finite automata on finite words.
- That the transducer model covers partial or asynchronous outputs, or
  nondeterministic transducers. It covers total deterministic Mealy and Moore
  machines on finite words.
- That the Lean development formalizes the full partition-refinement
  minimization algorithm. It proves the quotient state-count bound; the
  construction is checked against exhaustive word enumeration in Python.
- That the Lean development mirrors the union and intersection products. It
  records complement acceptance; the product constructions are checked against
  exhaustive word enumeration in Python.
- That `transition_monoid` is always the syntactic monoid of the language. It
  is the transition monoid of the supplied machine; the two coincide when the
  machine is minimal.
- That `syntactic_monoid` returns a canonical representative of the isomorphism
  class. It returns the concrete transition monoid of the minimal machine; the
  cardinality is invariant, but the index tuples follow that machine's state
  order.
- That the Lean development formalizes the equivalence decision procedure. It
  proves the pair-set cardinality bound; the decision and the witness search are
  checked against exhaustive word enumeration in Python.
- That `derivative_automaton` builds a canonical derivative automaton or a
  regular expression. It shifts the start state of the supplied machine; the
  transition table and accepting set are unchanged.
- That the module formalizes the Sauer-Shelah inequality or a probabilistic
  generalization bound. It enumerates finite growth and checks the bound on
  small classes; the probability statement is out of scope.
- That the counting formulas say anything about computational cost or
  tractability. They count objects, not steps.
- That the game model covers chance, simultaneous moves, mixed strategies, or
  infinite horizons. It covers finite deterministic perfect-information trees
  with integer payoffs.
- That `strategy_value = minimax` is proved in Lean for every finite game. The
  module checks it exhaustively on small trees; the general statement is the
  standard perfect-information theorem.
- That this settles the philosophy of mathematics or the philosophy of mind.

## 9. References

- Turing, A. M. (1936). "On Computable Numbers, with an Application to the
  Entscheidungsproblem." *Proceedings of the London Mathematical Society* 42,
  230–265.
- Church, A. (1936). "An Unsolvable Problem of Elementary Number Theory."
  *American Journal of Mathematics* 58, 345–363.
- Halmos, P. R., and Givant, S. (1998). *Logic as Algebra*. Mathematical
  Association of America. (Propositional derivations and modus ponens.)
- Mitchell, T. M. (1997). *Machine Learning*. McGraw-Hill. (Finite hypothesis
  classes and version spaces.)
- Vapnik, V. N., and Chervonenkis, A. Y. (1971). "On the Uniform Convergence of
  Relative Frequencies of Events to Their Probabilities." *Theory of
  Probability and Its Applications* 16, 264–280. (Shattering and capacity.)
- Sauer, N. (1972). "On the Density of Families of Sets." *Journal of
  Combinatorial Theory, Series A* 13, 145–147. (The growth bound.)
- Hopcroft, J. E., Motwani, R., and Ullman, J. D. (2006). *Introduction to
  Automata Theory, Languages, and Computation*. 3rd ed. Pearson.
  (Deterministic automata, product construction, and minimization.)
- Myhill, J. (1957). "Finite Automata and the Representation of Events."
  *WADD Technical Report* 57-624, 112–137. (State equivalence.)
- Nerode, A. (1958). "Linear Automaton Transformations." *Proceedings of the
  American Mathematical Society* 9, 541–544. (The Myhill-Nerode equivalence.)
- Zermelo, E. (1913). "Über eine Anwendung der Mengenlehre auf die Theorie des
  Schachspiels." *Proceedings of the Fifth International Congress of
  Mathematicians* 2, 501–504. (Backward induction in finite games.)
- Kuhn, H. W. (1953). "Extensive Games and the Problem of Information." In
  *Contributions to the Theory of Games* II, 193–216. (Perfect-information
  games and pure strategies.)
- `model/ai_math.py`, `tests/test_ai_math.py`, and `examples/ai_math.py` for the
  executable form.
