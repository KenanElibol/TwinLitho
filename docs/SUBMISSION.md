# Participant submission

Use this guide to prepare a submission for organizer review. The organizer supplies the submission channel and deadline.

Include:

1. A notebook or script that reproduces your predictions from the inputs.
2. Dependency and execution instructions, random seeds and training/validation split definitions.
3. A per-layout CSV with the same fields as the [reference CSV](../reference-results/benchmark.csv).
4. A short report following the outline below.

## Report outline

- **Method** — model inputs, loss, dose constraints, and any physics refinement.
- **Reproduction** — commands, environment, seeds, hardware and inference timing protocol.
- **Results** — mean IoU, Dice, contour distance, undefined contours, dose and inference time for each split. Include comparable baseline results.
- **Failure analysis** — at least one target, planned dose, developed pattern and error map.
- **Data use** — disclose training sources and any tuning against public evaluation layouts or process conditions. If you tuned on them, report a fresh held-out evaluation.
