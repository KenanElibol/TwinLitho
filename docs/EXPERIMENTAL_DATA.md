# Experimental PMMA and HSQ data

The [parameter table](../twinlitho_resists/parameters.csv) has 19 records. Each includes a source URL and a locator. The bundled loader returns missing cells as None and preserves line and area dose units.
The notebook embeds the same CSV for standalone use. Update the embedded snapshot whenever the packaged table changes.

- **PMMA on Si, 500 nm.** The six backscatter fits inform a coarse-grid or layout-level halo. They leave the forward width unspecified. The notebook reports how little of a centered halo falls within the local 40 nm image.
- **PMMA 950K on native-oxide Si.** The notebook compares two measured line doses targeting 10 nm trenches. Three AFM contrast-curve references remain available for later digitization.
- **HSQ on Si, 100 keV.** The notebook fits an effective local Gaussian model to two 20 nm HSQ line observations and checks its transfer to a dot. A bound hit or appreciable residual signals limited agreement. The 10 nm HSQ lines with a different developer are kept as separate reference observations.

The synthetic inverse-design split and reference results are unchanged. To train on experimental dose maps, collect matching input layouts, dose maps and developed contours with consistent process metadata.

The v2.0 virtual execution example uses synthetic instrument settings and the reference threshold. The published resist data are retained for the original calibration exercises; they do not establish instrument calibration or validate physical fabrication recipes.
