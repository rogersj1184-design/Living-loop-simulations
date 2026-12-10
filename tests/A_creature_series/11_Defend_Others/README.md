# Test 11 — Defend Others (protocol, written BEFORE the main run)

James's idea: compassionate creatures STICK UP FOR EACH OTHER. Builds on `village10x.py` (Test 10 / 10b): Test 09 village (homeostasis-only objective, optional breeding, depleting food, layout changes, BODY+MIND inheritance), plus GIVE / PUNISH / STEAL, social memory, inherited dials. Code: `code/village11.py`. With the self-shield mode it reproduces the 10b middle cell (k = 0.65, d = 0.03) exactly (checked on seed 5001).

## Rules added (KISS)
* **STEAL** (as 10b): thief pays 0.01; victim loses 0.10; thief keeps 0.65 × that.
* **INTERVENE (defend others)** — only in DO conditions. When a steal is attempted, every creature within 3 tiles of the *victim* (not the thief, not the victim, battery ≥ 0.15) independently decides whether to intervene, with probability sigmoid(w·φ). φ = [1, own standing of the victim, minus own standing of the thief, kin(defender, victim), is-partner, own surplus energy]; w starts from the inherited **protectiveness** dial (bias 4·(prot − 0.5) − 1) plus trust/kin-bias terms and is then updated by the loop (credit = 0.10 if the theft was blocked + anything the victim later gives back within 150 ticks, minus the 0.03 cost). Each intervener pays **0.03**. With *n* interveners the theft is **blocked with probability 1 − 0.5ⁿ** (1 → 0.50, 2 → 0.75, 3 → 0.875 — coalitions matter); if blocked, no energy moves and the **thief is fined 0.05**; if not, the theft goes through and the interveners still paid.
* **Reputation:** the victim records each intervener as a helper (like a gift of 0.05 if blocked, 0.02 if not); witnesses within 3 tiles record the intervener as a prosocial actor, and the blocked attempt as harm by the thief; the fined thief records who fined it. Standing (trust-weighted) is what drives later give / punish / intervene.
* **Dials:** generosity, trust, kin bias, punitiveness, conformity, **greed** (propensity to steal), and in DO conditions **protectiveness** (propensity to intervene; in SS conditions that slot is the 10b *vigilance* dial for the self-shield; in SO it is inert). Founders spread 0.03–0.97, children = parent mean + N(0, 0.07).
* No scripted types, no scripted resentment, no scripted retaliation, thief fine and defender cost are the only added payoffs.

## Conditions (12 villages each; seeds 5001 + 41 i, i < 12, matched to the Test 10 main run)
| code | steal | defence | loop |
|---|---|---|---|
| DO-LOOP | yes | defend others (intervene) | closed |
| SS-LOOP | yes | self-shield only (10b, k = 0.65, d = 0.03) | closed |
| SO-LOOP | yes | none (steal only) | closed |
| DO-OPEN | yes | defend others | no-loop (frozen after birth) |
Reference (same 12 seeds, from the Test 10 main run): OFF-LOOP (no social actions), SOC-LOOP (give + punish, no steal). 48 new villages, 3,000 ticks. Smoke-tested on one seed; nothing tuned.

## Pre-specified tests (unit = village, paired by seed, Wilcoxon signed-rank; Holm within family; all else exploratory)
* **A — population (loop conditions):** DO vs SO, DO vs SS, SS vs SO on mean population (3) and newborn survival to 100 (3) = 6.
* **B — does the loop matter:** DO-LOOP vs DO-OPEN on mean population and newborn survival = 2.
* **C — does defending suppress stealing:** steal attempts per living creature per 100 ticks in ticks 1500–3000: DO vs SO, DO vs SS (2); and within DO-LOOP, ticks 2000–3000 vs 500–1500 (1) = 3.
* **D — dial drift (DO-LOOP):** mean of the living at tick 3000 vs 0.5 for each of the 7 dials = 7.
* **E — does compassion/protectiveness pay (DO-LOOP, creatures that lived ≥ 200 ticks):** per-village Spearman between dial and outcome, tested across villages against 0: protectiveness vs offspring, protectiveness vs lifespan, generosity vs offspring, generosity vs lifespan, greed vs offspring, greed vs lifespan = 6. (Lifespan = ticks alive, capped at the end of the run.)
* **F — targeting/resentment (DO-LOOP):** per village (≥ 5 events), share of steals aimed at *generous* targets minus the neighbour baseline; at *recent defenders* (intervened in the prior 300 ticks) minus baseline; and the same two for punishes = 4.
* **Exploratory:** type shares (thieves, defenders, givers, …), coalition sizes and success rates, the lifetime comparison of thieves vs protectors vs givers (offspring, lifespan), retaliation of fined thieves against their fining defenders, SS vs DO details, any other comparison, marked as such.

## Types (previous 500 ticks, snapshots every 250, living with age ≥ 50)
Exploiter (≥ 3 steals, steals ≥ gives); occasional thief (≥ 3 steals, fewer than gives); **defender** (≥ 3 defend actions — interventions in DO, self-shields in SS); punisher (≥ 3 punishes); giver (≥ 4 gives); loner. Coalition = a steal with ≥ 2 interveners.

## Limitations stated up front
Thresholds and the 1 − 0.5ⁿ rule are my choices; ~8-creature villages; social memory not inherited; only one setting of k, d, fine and intervention cost is tested here (10b showed no sensitivity to k and d in the self-shield version, not for this mechanism).
