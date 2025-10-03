# Kernel-Flattened Neighborhoods 

## Primary Algorithm

This algorithm is supposed to do a "kernel convolution" over GIS space and "flatten" areas of similar characteristics while leaving areas with high variation relatively unchanged.
These flattened regions will form the basis of neighborhood definitions, used in property valuation and modeling.

In images, this algorithm leaves behind "color blocks" that have been flattened into 1 variant of that color but the shape is still preserved.
The hope is that a similar algorithm that operates over GIS instead of an image and attribute space instead of color space will produce sharply delineated market areas that can be used in property mass appraisal.

1. Prepare data
   1. Ensure that we have geometry and at least 1 other attribute
   2. Extract parcel centroids
   3. Extract parcel areas if desired
   4. Get min and max X coord of all parcels
   5. Get min and max Y coord of all parcels
   6. Get min and max circumscribed radius of all parcels
   7. Normalize all fields we want to study into a 0-100 range with 0 being the new global min and 100 being the new global max
2. Min kernel size is 2x min circumscribed radius
3. Max kernel size is ~2x max circumscribed radius
4. Sweep a kernel over a GIS space, collecting "volatility" scores for each kernel
5. Volatility is:
   1. Get median of each attribute in the kernel
   2. For each parcel centroid in the kernel
      1. get the sum of squares of differences from the medians for each attribute
   3. Sum them up and that's the volatility score of this particular kernel
6. Drop any kernels that have 0 volatility (No parcels, 1 parcel, already flattened)
7. Sort kernels by volatility
8. Take the X% (configurable by user) least volatile kernels and flatten all parcels within it by assigning the median of each attribute to each parcel in that kernel window
9. Display results
10. Repeat form step 4 until space is flattened to user's satisfaction

## Tech stack

We will be using python with Pandas, GeoPandas, and Numpy. The primary user interface will be via Jupyter notebooks with python helper files that handle the grunt work of actually running the algorithm.

### main.ipynb

* Imports the helper files
* Has cells that invoke the ingest function, normalize function, and finally the generate function.
* We'll be experimenting with optimal number of passes and volatility percentages, so we can just specify them from the notebooks

### prep.py

#### ingest

Accepts a gpkg, shapefile, or parquet file and parses it with geopandas

Ensures the shapes include a primary_key attribute.

Ensures the shapes have 1 or more other fields to regress over

#### normalize

Accepts the geodataframe and a list of fields the user wants to use

For each numeric field the user wants, find the global min and global max of that field and normalize those values to the 0-100 range with 0 being the global min and 100 being the global max
For each categorical field the user wants, create a dummy value named <field_name>_<value_variant> for each value variant. Set it to 0 if it's not that value variant and set it to 100 if it is that value variant. 

### volatility.py

#### get intersections

Accepts geodataframe and kernel window.

Returns a modified version of the kernel window with the kernel's subject_parcels and subject_parcels_count filled out. (A parcel is considered to be in the kernel if the parcel's centroid is within the window.)

#### get_volatilities

Accepts geodataframe, a kernel window, and a list of studied attributes.

Returns a modified kernel window with the volatility score computed as specified above.

#### flatten

Accepts geodataframe, a kernel window, and a list of studied attributes.

Modifies parcels in the geodataframe to be the median of all studied attributes that are within this kernel window.

### kernel_windows.py

Kernel window objects will have:
* x_min (longitude, denoted as float)
* x_max (longitude, denoted as float)
* y_min (latitude, denoted as float)
* y_max (latitude, denoted as float)
* volatility (float)
* subject_parcels (list of primary keys of contained parcel centroids, denoted as list[string])
* subject_parcels_count (int)

### kernels.py

Generates kernel windows in response to specifications.

For this first version, all kernels will be lat/long squares that will tile the space.

Parameters to function will be:
* min longitude of area
* max longitude of area
* min latitude of area
* max latitude of area
* number of divisions
* offset_right = False
* offset_down = False

If both offsets are false, this should generate a list of kernel window objects that tile the space.

If offset_right is true, this should generate the list as normal, but then shift all parcels over by half their width.

If offset_down is true, this should generate the list as normal, but then shift all parcels down by half their height.

### generate.py

Runs the algorithm.

Accepts geodataframe, studied_params, passes, drop percent, save_intermediates

1. Generates kernels if they don't already exist.
2. Decorates kernels with intersections
3. Drops kernels with 0 or 1 intersections
4. Decorates kernels with volatilities
5. Flattens according to percentages
6. Outputs the resulting geodataframe as a parquet
7. Repeats as many times as indicated by passes
   1. Each pass alternates which set of kernels is used, top-left, bottom-right, top-right, bottom-left