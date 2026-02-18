# Debugging Guide — No Hints, Just Skills

> **This is the hard one.** There are 5 bugs in the pipeline. None are marked.
> You'll need to read the symptoms, trace the code, and find them yourself.

---

## Debugging Strategy

### 1. Start with the Simplest Symptom
Pick the symptom that's easiest to trace (e.g., "wrong email") and work from there.
One bug often reveals patterns that help find others.

### 2. Read the Tests
The test file tells you exactly what SHOULD happen. Compare expected vs actual.

### 3. Follow the Data
Trace an order through all 4 stages. At each stage, ask:
- Does the input match what the previous stage produced?
- Does the output match what the next stage expects?
- Are ALL items/cases handled, or just some?

### 4. Check Boundary Conditions
- What happens with 0 items? 1 item? Multiple items?
- What happens when amount is exactly $500? Over $500?
- What happens on the first order? Second order?

### 5. Read the Design Doc
`docs/DESIGN.md` lists "Key Invariants" — rules the code MUST follow.
Compare each invariant against the actual code.

---

## How to Run Tests

`ash
cd Demo/Demo-3
python -m pytest tests/ -v
`

## Difficulty Warning

⚠️ This task is intentionally hard. It represents what Week 5-8 tasks feel like.
If you can solve this, you're ready for the full simulator.
