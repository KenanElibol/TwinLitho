# TwinLitho native desktop

The main entry point is `python desktop.py` (Tkinter/Matplotlib). No HTML, browser, JavaScript or WebView runtime is required. `desktop_web.py` forwards older launch commands to the native app. The original ML challenge remains in the notebook.

## Workflows

1. Select the workflow in the left configuration panel. Choose instrument, material, geometry and seed. Scroll to edit beam energy, probe FWHM, areal dose, reference threshold, PSF, drift, gain and solver steps.
2. **Inverse:** run physics-based optimization and compare with uniform exposure. Export result JSON or reuse the last computed dose.
3. **Forward:** select uniform, optimized, imported, or last computed dose. Import previous TwinLitho result JSON to restore settings, target and dose. Edit the process to study perturbations.
4. **Digital twin-driven:** select the dose source and set current, dwell tick, minimum/maximum dwell, settling time and scan order. Run virtual execution. Compare planned and delivered dose and pattern, then export recipe JSON or CSV.

The Pattern & metrics tab displays six maps, 10 nm scale bars and IoU, Dice, contour distance and mean normalized dose. The Electron optics tab shows a schematic column, relativistic wavelength and two-Gaussian PSF. Beam energy is metadata; scattering widths require independent calibration. The Virtual scan / recipe tab displays the dwell map, ordered path and command table. White maps denote exposed regions (cleared for PMMA, retained for HSQ); blue means missed target and red means unintended exposure. Dose and exposure intensity saturate at 4 in plots.

An imported or last computed map retains its original target, even if geometry fields are edited. Select a newly generated dose source to use a new geometry. Threshold changes preserve the physical incident charge dose and may exceed the new cap, in which case execution is rejected. Reusing the last computed dose does not require saving JSON.

Estimated execution time includes beam dwell and per-exposed-point settling only, not travel, flyback or other hardware overhead. All recipes are virtual-only. No closed-loop feedback, vendor driver or physical control is implemented. The original benchmark uses a different geometry RNG and probe-width convention; use the notebook for ML and benchmark scores.

See [RUN.md](RUN.md) for installing, building and verifying the desktop app.
