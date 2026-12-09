# Death as the Recycling of Information

> **Source:** the instruction "death as the recycling of information"
> (2026-12-09).
> **Status:** finite information bookkeeping. Permutation invariance, erasure
> accounting, and the data-processing inequality are standard, checkable
> statements. The identification of "death" with a reset or a relabeling is a
> model, clearly labelled and not a physical claim.

## 1. The claim, split in two

The sentence can be read in two ways.

1. **Exact reading.** A finite information state is transformed by a map. If
   the map is a bijection, no distinction is lost. If the map collapses a
   subsystem, the missing entropy is not annihilated; it must appear in the
   environment. Correlations obey the same accounting.
2. **Interpretive reading.** "Death" is modelled as either the relabeling of
   states or the reset of a subsystem. This is a useful bookkeeping picture.
   It is not a biological or cosmological theory.

Only the first reading is asserted here. Everything below is a theorem about
finite probability distributions, not a claim about organisms.

## 2. Relabeling: a permutation loses nothing

Let \(p=(p_1,\dots,p_n)\) be a probability vector and let \(\pi\) be a
permutation of \(\{1,\dots,n\}\). The pushed-forward vector is

\[
(\pi_*p)_{\pi(i)}=p_i .
\]

Shannon entropy is a sum over outcomes:

\[
H(p)=-\sum_{i=1}^{n}p_i\log_2 p_i .
\]

Reindexing the sum by \(\pi\) changes no term. Therefore

\[
H(\pi_*p)=H(p).
\]

A permutation is a change of labels, not a loss of information. In the module,
`recycle(state, permutation)` performs the push-forward and the entropy is
invariant. The uniform distribution is a fixed point: relabeling cannot create
or destroy uniformity.

## 3. Erasure: the ledger moves the entropy

A reset collapses the subsystem onto one outcome:

\[
p\longmapsto e_j=(0,\dots,1,\dots,0).
\]

The subsystem entropy becomes

\[
H(e_j)=0.
\]

The erased quantity \(H(p)\) does not disappear from the closed system. If the
subsystem is erased while in contact with an environment, the environment's
entropy increases by at least \(H(p)\):

\[
\Delta S_{\text{env}}\ge H(p).
\]

The bound is saturated by an optimal erasure protocol. This is the content of
Landauer's principle, and the energy cost is at least

\[
E\ge k_BT\ln 2\,H(p).
\]

The per-bit cost \(k_BT\ln 2\) is not re-derived here. Its canonical statement
is the Landauer entry in `VACUUM_INFO.md` (§3, "Protect", and the quantitative
table in §4), and its single implementation is
`model.vacuum_info.landauer_energy`. `erasure_ledger(state, temperature)`
imports that function and multiplies the shared per-bit cost by the erased
bits, so the two documents cannot drift apart.

`erasure_ledger(state, temperature)` returns

- `bits_before = H(p)`,
- `bits_after = 0`,
- `environment_bits = H(p)` as a lower bound,
- `energy = k_BT\ln 2\,H(p)`.

The environment term is a bound, not an equality for every physical process.
The ledger says that the subsystem's information is *accounted for*, not that
it remains readable.

## 4. Correlation: a local reset cannot create information

For a joint distribution \(p(x,y)\), the mutual information is

\[
I(X;Y)=\sum_{x,y}p(x,y)\log_2\frac{p(x,y)}{p(x)p(y)}.
\]

Two standard facts hold.

- **Permutation invariance.** Relabeling either subsystem reindexes the sum, so
  \(I\) is unchanged. `recycled_joint` implements this.
- **Data processing.** A channel applied to one subsystem cannot increase
  \(I\). A reset is such a channel, and after a reset the two subsystems are
  independent:

\[
I(X;Y)=0.
\]

`reset_joint` implements the reset. The destroyed correlation is the
information that the environment must carry; it is not a quantity that the
subsystem keeps.

## 5. A numerical example

Take the four-state distribution

\[
p=(0.4,\,0.3,\,0.2,\,0.1).
\]

Its entropy is

\[
H(p)=1.846439\ldots\ \text{bits}.
\]

A four-cycle relabels it to \((0.1,0.4,0.3,0.2)\) and leaves the entropy at
\(1.846439\ldots\) bits. Resetting it gives \((1,0,0,0)\), so the subsystem
entropy is zero and the environment carries at least \(1.846439\ldots\) bits.
At \(300\ \mathrm K\) the Landauer lower bound is

\[
E\ge k_B(300)\ln 2\,(1.846439\ldots)
\approx 5.301\times10^{-21}\ \mathrm J.
\]

For the correlated joint

\[
p(x,y)=\begin{pmatrix}0.4&0.1\\0.1&0.4\end{pmatrix},
\]

the mutual information is \(0.278072\ldots\) bits. A flip of either axis
leaves it at \(0.278072\ldots\) bits; a reset of either axis sends it to zero.

## 6. What is claimed

- A permutation of finitely many states preserves Shannon entropy exactly.
- A reset sends the subsystem entropy to zero, and the erased entropy is a
  lower bound on the environment's entropy increase.
- Landauer's bound prices that erasure at \(k_BT\ln 2\) per bit.
- A permutation preserves mutual information; a local reset destroys it.
- These are standard finite-information statements, implemented exactly.

## 7. What is not claimed

- That biological death is literally a permutation or a reset. The map is a
  model chosen for its information accounting.
- That the erased information remains accessible, recoverable, or personal.
  The environment carries entropy, not a readable record.
- That the environment's entropy increase equals \(H(p)\) in every process.
  The ledger records a lower bound.
- That Landauer's bound is the only energetic cost of a real process.
- That consciousness, identity, or memory survives in the environment.
- That this explains cosmology, black-hole information, or the Fold corpus.
  Those are separate discussions with their own status labels.

## 8. References

- Shannon, C. E. (1948). "A Mathematical Theory of Communication." *Bell
  System Technical Journal* 27, 379–423.
- Landauer, R. (1961). "Irreversibility and heat generation in the computing
  process." *IBM Journal of Research and Development* 5, 183–191.
- Bennett, C. H. (1982). "The thermodynamics of computation — a review."
  *International Journal of Theoretical Physics* 21, 905–940.
- Cover, T. M., and Thomas, J. A. (2006). *Elements of Information Theory*,
  2nd ed. Wiley. (Entropy, mutual information, and data processing.)
- `model/info_recycling.py`, `tests/test_info_recycling.py`, and
  `examples/death_recycling.py` for the executable form.
- `VACUUM_INFO.md` for the canonical Landauer cost and
  `model.vacuum_info.landauer_energy` for its implementation.
