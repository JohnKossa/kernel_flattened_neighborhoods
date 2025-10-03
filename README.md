# Kernel-Flattened Neighborhoods

This repository contains an implementation of the Kernel-Flattened Neighborhoods algorithm for GIS data. The algorithm performs a "kernel convolution" over GIS space and "flattens" areas of similar characteristics while leaving areas with high variation relatively unchanged.

## Overview

In images, this algorithm leaves behind "color blocks" that have been flattened into one variant of that color while preserving the shape. The goal is to apply a similar algorithm to GIS data to produce sharply delineated market areas that can be used in property mass appraisal.

## Algorithm Steps

1. Prepare data
   - Ensure that we have geometry and at least 1 other attribute
   - Extract parcel centroids
   - Extract parcel areas if desired
   - Get min and max X coord of all parcels
   - Get min and max Y coord of all parcels
   - Get min and max circumscribed radius of all parcels
   - Normalize all fields we want to study into a 0-100 range

2. Define kernel sizes
   - Min kernel size is 2x min circumscribed radius
   - Max kernel size is ~2x max circumscribed radius

3. Sweep a kernel over a GIS space, collecting "volatility" scores for each kernel

4. Calculate volatility
   - Get median of each attribute in the kernel
   - For each parcel centroid in the kernel, get the sum of squares of differences from the medians for each attribute
   - Sum them up to get the volatility score

5. Drop any kernels that have 0 volatility (No parcels, 1 parcel, already flattened)

6. Sort kernels by volatility

7. Take the X% (configurable by user) least volatile kernels and flatten all parcels within it by assigning the median of each attribute to each parcel in that kernel window

8. Repeat until space is flattened to user's satisfaction

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/kernel-flattened-neighborhoods.git
   cd kernel-flattened-neighborhoods
   ```

2. Install the required dependencies:
   ```
   pip install pandas geopandas numpy matplotlib tqdm
   ```

## Usage

1. Prepare your GIS data in one of the supported formats (GPKG, Shapefile, or Parquet).

2. Update the `file_path` variable in `main.py` to point to your data file.

3. Update the `fields_to_normalize` list in `main.py` with the fields you want to include in the algorithm.

4. Run the script:
   ```
   python main.py
   ```

5. The results will be saved in the `output` directory.

## Module Structure

- **kernel_windows.py**: Defines the KernelWindow class that represents a kernel window in GIS space.
- **kernels.py**: Contains functions to generate kernel windows based on specifications.
- **prep.py**: Contains functions for data ingestion and normalization.
- **volatility.py**: Contains functions for finding intersections, calculating volatility scores, and flattening parcels.
- **generate.py**: Contains the main algorithm implementation.
- **main.py**: Demonstrates how to use the algorithm.

## Parameters

- **passes**: Number of passes to run the algorithm. Each pass alternates which set of kernels is used.
- **drop_percent**: Percentage of least volatile kernels to flatten in each pass.
- **save_intermediates**: Whether to save intermediate results after each pass.
- **output_dir**: Directory to save output files.

## Example

```python
# Import required libraries
import geopandas as gpd
from prep import ingest, normalize
from generate import run_algorithm

# Ingest the data
gdf = ingest("path/to/your/data.gpkg")

# Normalize the fields
fields_to_normalize = ["field1", "field2"]
normalized_gdf = normalize(gdf, fields_to_normalize)

# Run the algorithm
result_gdf = run_algorithm(
    normalized_gdf,
    fields_to_normalize,
    passes=3,
    drop_percent=10,
    save_intermediates=True,
    output_dir="output"
)

# Save the results
result_gdf.to_parquet("output/final_result.parquet")
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.