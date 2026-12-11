# TwinLitho dashboard

Open [TwinLitho.html](../TwinLitho.html) in a modern browser to run offline. The simulator and visualizations are embedded in that file. If GitHub Pages is configured for this directory, its index page opens the same dashboard.

## Desktop window

In the extracted repository folder on Windows, run:

```powershell
python -m pip install -r requirements-desktop.txt
python desktop_web.py
```

The desktop window uses the same HTML dashboard and requires the Windows WebView2 runtime. The optional Tk comparison tool can also be launched with `python desktop.py` after installing requirements.txt. It uses the Python simulator and exports NPZ arrays.

## Run an experiment

1. Select SEM or STEM, PMMA/Si or HSQ/Si, and a target geometry.
2. Adjust energy, probe FWHM, uniform areal dose, reference threshold, drift, exposure gain, solver steps, and the short- and long-range PSF settings.
3. Click **Compare methods** to refresh uniform and optimized dose maps, developed masks, and metrics. The SEM/STEM cutaway and radial kernel are side by side at wide desktop sizes. **Enlarge column** opens a larger cutaway view.
4. Click **Export JSON** to save settings, maps, exposures, and scores from the completed run.

Beam energy updates the wavelength readout. The probe FWHM is combined in quadrature with the editable short-range scattering width, and the entered areal dose is divided by the reference threshold. The inverse dose is limited to four times that threshold. The presets are synthetic.

The browser generates target layouts with a JavaScript random-number generator. A matching seed can produce different geometry in the Python benchmark. Use the [challenge notebook](../TwinLitho_Challenge.ipynb) for the published benchmark protocol, ML training, and experimental calibration exercises.
