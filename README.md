# InSAR Land Subsidence Workflow

This repository contains a reproducible workflow for land subsidence analysis using HyP3 InSAR Gamma products and MintPy time-series processing.

The full methodology, processing notes, and technical background are documented separately. This repository focuses on the scripts, notebooks, and practical workflow needed to prepare, align, and process interferometric products.

## Workflow Summary

The processing pipeline includes:

1. HyP3 interferogram download using a project-based naming structure.
2. Clipping of interferogram products to the area of interest (AOI).
3. Raster alignment to a common grid.
4. Identification and validation of stable reference points.
5. MintPy time-series inversion and velocity estimation.
6. Approximate vertical land subsidence mapping from LOS displacement.

## Repository Contents

```text
.
├── README.md
├── docs/
│   └── Documentation-on-land-subsidence.pdf
├── scripts/
│   └── 1_download_interferogram.py
├── notebooks/
│   ├── 2_clip_interferogram_op.ipynb
│   ├── 3_align_interferogram_raster.ipynb
│   ├── 4_land_sub_auto_refpoint.ipynb
│   ├── 5_find_common_ref_points.ipynb
│   └── 6_land_sub_common_refpoint.ipynb
├── data/
│   └── usgs_credentials_sample.csv
└── .gitignore
```

## Main Files

- `1_download_interferogram.py`: downloads HyP3 products using a project identifier and credential file.
- `2_clip_interferogram_op.ipynb`: clips interferogram rasters to the AOI.
- `3_align_interferogram_raster.ipynb`: aligns all rasters to a shared grid.
- `4_land_sub_auto_refpoint.ipynb`: runs MintPy processing with an automatic reference point workflow.
- `5_find_common_ref_points.ipynb`: validates a common stable reference point across frames.
- `6_land_sub_common_refpoint.ipynb`: runs MintPy processing using a shared reference point for multi-frame analysis.

## Requirements

Typical dependencies include:

- Python
- Jupyter / JupyterLab
- GDAL
- Rasterio
- GeoPandas
- Shapely
- NumPy
- Pandas
- HDF5 / h5py
- MintPy
- HyP3 SDK / ASF search tools

## Setup

Create a Python environment and install the required packages before running the workflow.

Example:

```bash
conda create -n insar_env python=3.10 -y
conda activate insar_env
conda install -c conda-forge gdal rasterio geopandas pandas shapely numpy h5py jupyterlab -y
pip install mintpy asf-search hyp3-sdk
```

## How to Use

1. Clone the repository.
2. Update file paths, AOI paths, and project names in the scripts/notebooks.
3. Place your HyP3 downloads in the expected input folder.
4. Run the workflow in sequence.
5. Review the output rasters and validate the reference point if using multiple frames.

## Output Products

The workflow generates products such as:

- `timeserieslastlosm.tif`
- `velocitylosmperyear.tif`
- `velocityverticalapproxmperyear.tif`

These correspond to cumulative LOS displacement, LOS velocity, and approximate vertical deformation rate.

## Data and Privacy

- Do not commit real credentials, tokens, or private access files.
- Use `usgs_credentials_sample.csv` only as an example template.
- Large raster outputs and intermediate processing files should not be committed unless they are small example files.

## Documentation

See the detailed workflow documentation in the `docs/` folder for methodology, processing logic, and reference-point strategy. Separate document added with steps to submit insar-gamma jobs for interferogram generation, which is the initial step in the workflow.