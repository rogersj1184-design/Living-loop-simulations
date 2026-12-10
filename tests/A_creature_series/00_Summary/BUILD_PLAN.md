# Living Loop — build plan

James, this is the roadmap for actually building the creature from your thesis.
**Life is a loop, not a part.** We start small and only get bigger when the small
version already works.

---

## The loop (what every version runs)

Every step, in this order:

```
          ┌──────────────────────────────────────────────┐
          │                                              │
          ▼                                              │
     ┌─────────┐    ┌──────────┐    ┌────────┐          │
     │  SENSE  │───▶│  PREDICT │───▶│  FEEL  │          │
     │ skin +  │    │ "what    │    │ valence│          │
     │ body    │    │ should I │    │ +      │          │
     │ budget  │    │  feel?"  │    │ arousal│          │
     └─────────┘    └──────────┘    └────────┘          │
                                              │          │
                                              ▼          │
                                       ┌─────────┐      │
                                       │   ACT   │      │
                                       │ stay    │      │
                                       │ alive,  │      │
                                       │ be      │      │
                                       │ curious │      │
                                       └─────────┘      │
                                              │          │
                                              ▼          │
                                       ┌─────────┐      │
                                       │ UPDATE  │      │
                                       │ learn,  │      │
                                       │ remember│      │
                                       │  sleep  │──────┘
                                       └─────────┘
```

Same loop as a mermaid diagram (renders on GitHub / many markdown viewers):

```mermaid
flowchart LR
    SENSE["SENSE<br/>skin + body budget"] --> PREDICT["PREDICT<br/>what should I feel?"]
    PREDICT --> FEEL["FEEL<br/>valence + arousal"]
    FEEL --> ACT["ACT<br/>stay alive, be curious"]
    ACT --> UPDATE["UPDATE<br/>learn + remember + sleep"]
    UPDATE --> SENSE
```

If you cut any arrow, it stops being a living loop. That is the test later on.

---

## How a body "feels" without nerves

Think of each patch of digital skin as a radio stuck on one quiet station
when nothing is happening. That quiet tone is the **baseline**.

```
signal  1.0 |                    ⚡ PAIN
            |                 /
        0.7 |          ~~~~~~~   discomfort
            |         /
        0.6 |========/===========  comfort band
        0.5 |------ baseline ----  (at rest)
        0.4 |========\===========  comfort band
            |         \
        0.3 |          ~~~~~~~   discomfort
            |                 \
        0.0 |                    ⚫ NUMB  (dead signal → alarm → LOOK)
```

- A warm breeze nudges the tone up a little. Leaves hitting the skin nudge it more.
- Inside the comfort band: fine.
- Outside it: discomfort, scaling up to pain.
- A **dead** signal is not "quiet." Quiet is the baseline. Zero is numbness.
  Numbness itself is an alarm: "why is this patch silent?" The creature has to
  **LOOK** and find a cause (hazard, damage, etc.).

The brain is never just listening. It is also **guessing** what the next tone
will be. What the creature "feels" is a blend of the guess and the real
signal — so if it just touched something hot, the next thing can feel hot
for a moment even when it isn't, until the error corrects the guess.
That is your hot/cold idea.

---

## Personality is dials, not a costume

Each creature is born with three **seed priors** (dials). Experience turns
those starting pulls into a style of living:

| Dial          | High means…                         | Low means…                  |
|---------------|-------------------------------------|-----------------------------|
| Curiosity     | Goes toward the unknown             | Sticks to what it knows     |
| Caution       | Treats risk and empty battery early | Pushes closer to the edge   |
| Sociability   | Stays near the other being          | Mostly ignores it           |

We do **not** hand out bonus points for "be romantic" or "be adventurous."
Those would get farmed. The creature gets internal pay: stay alive, keep
predictions working, notice something new. A little **parent praise** is
allowed only in the womb, like a parent saying "yes, that," and then it stops.

---

## Gestation, then the real world

```
  WOMB (safe)                         HARD WORLD
  lots of food                        scarcer food
  almost no hazards                   heat, cold, hazards
  overbuilt connections               unused connections PRUNED
  learns fast                         learns slower
  parent praise on                    praise off
  ─────────────────▶ prune ──────────▶ released
```

Then, when things are calm, it **sleeps**: it replays the day's memories
into the model, but it protects the important old knowledge so a new day
doesn't wipe out what already mattered.

---

## The five stages

### Stage 1 — 2D grid creature  ← you are here

A small Python world (a grid, like a tiny board game). Three creatures with
different dials grow up in a womb, get pruned, and are released into a harder
map. One ablation run (feelings removed) checks whether the loop really needs
that piece.

**What you can already ask of it:** not "do you feel alive?" in words, but
"did it protect its battery, explore on its own, and grow a style?" Those
are the honest tests at this size.

**Run it:** `python living_loop.py` (needs numpy and matplotlib). It writes
`RESULTS.md` and `results_chart.png`.

### Stage 2 — richer 3D body (MuJoCo or Unity)

Give it a body that has weight, joints, and heat, not just a square on a
grid. Same loop. Same dials. Now "move" is real physics, and the battery,
temperature, and wear come from motors actually working. MuJoCo is the
lighter scientific option; Unity is the more visual one.

Do this only after Stage 1's personalities and the ablation still make sense.

### Stage 3 — a grounded voice

Add a small language model that is **only allowed to read** the creature's
internal state: feelings (valence, arousal), memory, self-model, skin and
budget. When you ask "do you feel alive?" the answer has to come from that
body, not from training text. If the battery is low and arousal is high,
it should talk like a thing that's in trouble — because that's what's on
the inside, not because a chatbot was told to role-play.

This is how you avoid the "a recording can say I want to live" problem.

### Stage 4 — ablation tests vs the thesis predictions

Run the full loop against versions with one pillar cut out, and compare
them to what the paper already predicts. For example:

- feelings removed (started in Stage 1)
- the loop opened (sense and act, but no update)
- no sleep / no protection of old knowledge
- no body budget

The full loop should look more like a self-maintaining creature than the
broken ones. If it doesn't, the design — not the slogan — has to change.

### Stage 5 — a cheap hobby robot ($100–300)

Move the same program onto a small real body (a simple wheeled or tracked
kit with a battery monitor, a few contact or temperature sensors, and a
camera or distance sensor for LOOK). The tests stay the same: does it
protect its battery, explore, and keep a style? The voice, if Stage 3 is
ready, still only gets to see the robot's own insides.

---

## What Stage 1 is not

It is not conscious. It is not a proof. It is a working sketch of the loop,
small enough to run on a normal computer, honest enough that you can see
when a piece fails. That is the point of starting here.

---

## Suggested next step

After you look at `RESULTS.md` and the chart: if the three personalities
actually diverged, and the feelings ablation changed survival the way the
thesis expected, **Stage 2** is the right next build. If something didn't
show up, tighten Stage 1 first — don't skip ahead to a 3D body or a voice
until the loop is doing the work on the grid.
