# Challenge brief

## Task

For each binary target mask, return a dose array of the same shape. Rows represent y and columns represent x. Use the 80 × 80 lattice at 0.5 nm per pixel for the reference benchmark. Dose must be finite and between zero and the nominal process cap of 4.0 in threshold-normalized units.

The simulator convolves the dose with a two-Gaussian point-spread function, applies integer-pixel drift and scales the resulting exposure by a process gain. Hard development marks pixels with exposure at or above 1. The target describes the exposed region, interpreted as nominally cleared in positive-tone PMMA and retained in negative-tone HSQ.

## Evaluation

| Split | Layouts | Scoring condition |
| --- | --- | --- |
| Held-out layouts | 12 lines, dots and rings | Nominal |
| Unseen bowties | 8 bowties | Nominal |
| Process shift | Same 12 held-out layouts | Broader core, lower gain and different drift |

Report mean per-layout **intersection over union** as the primary metric. Include Dice, symmetric mean contour distance in nm, missing-contour count, mean dose and per-layout inference time. Exclude undefined contour distances from the mean and disclose how many were undefined. Measure wall-clock time for dose prediction, including refinement, with training and forward scoring outside the timer.

Use the nominal planner inputs for the shifted-process benchmark. The shift is visible in the public notebook for teaching. Use a fresh hidden process or fresh layouts if ranking teams.

## Starting points

Compare candidates against uniform dose and the projected-gradient baseline. Try tuning the inverse objective on validation masks, adding multiscale features, learning a convolutional dose predictor, or training over a process distribution. Report gains and failures separately for all three splits.

## v2.0 digital twin extension

Reuse previous TwinLitho JSON parameters and dose maps to predict forward exposure and to generate virtual SEM/STEM exposure sequences. Translate normalized dose to physical charge dose using the reference threshold and convert to dwell time with measured or assumed beam current. Enforce virtual dwell limits and timing quantization, and simulate the delivered pattern. Export machine-readable instructions with beam blanking during movement. Compare planned and delivered dose RMSE, estimated dwell-plus-settling time, omitted/clipped points and pattern IoU. Optionally compare a revised exposure plan under a perturbed process on a fresh simulated trial. Physical hardware integration and automatic feedback are not required. The original inverse benchmark remains unchanged and is the primary scoring protocol.

The native desktop application (`desktop.py`) is the interactive companion; use the notebook for the unchanged ML scoring protocol. See [running guide](RUN.md).
