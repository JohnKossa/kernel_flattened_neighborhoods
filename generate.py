import geopandas as gpd
import os
from tqdm import tqdm

from kernels import generate_all_kernel_sets, create_geodataframe_from_kernels
from volatility import get_intersections, get_volatilities, flatten

def run_algorithm(gdf, studied_attributes, passes=1, drop_percent=10, save_intermediates=False, output_dir=None):
    """
    Run the kernel-flattened neighborhoods algorithm.
    
    Args:
        gdf (gpd.GeoDataFrame): The GeoDataFrame containing parcels
        studied_attributes (list): List of attribute names to include in the algorithm
        passes (int, optional): Number of passes to run. Defaults to 1.
        drop_percent (int, optional): Percentage of least volatile kernels to flatten. Defaults to 10.
        save_intermediates (bool, optional): Whether to save intermediate results. Defaults to False.
        output_dir (str, optional): Directory to save output files. Required if save_intermediates is True.
        
    Returns:
        gpd.GeoDataFrame: The final GeoDataFrame with flattened attributes
        
    Raises:
        ValueError: If an attribute is not found in the GeoDataFrame or if output_dir is not provided when save_intermediates is True
    """
    # Validate inputs
    for attr in studied_attributes:
        if attr not in gdf.columns:
            raise ValueError(f"Attribute '{attr}' not found in the data")
    
    if save_intermediates and not output_dir:
        raise ValueError("output_dir must be provided when save_intermediates is True")
    
    if save_intermediates and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Get the bounds of the data
    min_x = gdf['centroid_x'].min()
    max_x = gdf['centroid_x'].max()
    min_y = gdf['centroid_y'].min()
    max_y = gdf['centroid_y'].max()
    
    # Get the min and max circumscribed radius
    min_radius = gdf['circumscribed_radius'].min()
    max_radius = gdf['circumscribed_radius'].max()
    
    # Calculate the number of divisions based on the min and max kernel size
    # Min kernel size is 2x min circumscribed radius
    # Max kernel size is ~2x max circumscribed radius
    min_kernel_size = 2 * min_radius
    max_kernel_size = 2 * max_radius
    
    # Calculate the number of divisions to achieve the desired kernel size
    # We want the average kernel size to be between min_kernel_size and max_kernel_size
    x_range = max_x - min_x
    y_range = max_y - min_y
    
    # Use the larger range to determine the number of divisions
    range_to_use = max(x_range, y_range)
    
    # Calculate divisions to achieve the desired kernel size
    # We'll aim for a kernel size that's the average of min and max
    target_kernel_size = (min_kernel_size + max_kernel_size) / 2
    num_divisions = int(range_to_use / target_kernel_size)
    
    # Ensure we have at least 2 divisions
    num_divisions = max(2, num_divisions)
    
    print(f"Using {num_divisions} divisions for kernel generation")
    
    # Generate all kernel sets
    # Generate all kernel sets
    kernel_sets = generate_all_kernel_sets(min_x, max_x, min_y, max_y, num_divisions)

    # Compute intersections for all kernels in all kernel sets
    for kernel_set_key, kernels in kernel_sets.items():
        print(f"Computing intersections for kernel set: {kernel_set_key}")
        for i in tqdm(range(len(kernels))):
            kernels[i] = get_intersections(gdf, kernels[i])

    # Make a copy of the GeoDataFrame to work with
    result_gdf = gdf.copy()

    # Run the algorithm for the specified number of passes
    for pass_num in range(passes):
        print(f"Running pass {pass_num + 1}/{passes}")
        
        # Determine which kernel set to use for this pass
        kernel_set_keys = list(kernel_sets.keys())
        kernel_set_key = kernel_set_keys[pass_num % len(kernel_set_keys)]
        kernels = kernel_sets[kernel_set_key]
        
        print(f"Using kernel set: {kernel_set_key}")
        
        # Step 2: Drop kernels with 0 or 1 intersections
        kernels = [k for k in kernels if k.subject_parcels_count > 1]
        
        if not kernels:
            print("No valid kernels found. Stopping algorithm.")
            break
        
        # Step 3: Decorate kernels with volatilities
        print("Calculating volatilities...")
        for i in tqdm(range(len(kernels))):
            kernels[i] = get_volatilities(result_gdf, kernels[i], studied_attributes)
        
        # Step 4: Sort kernels by volatility
        kernels.sort(key=lambda k: k.volatility)
        
        # Step 5: Take the X% least volatile kernels and flatten them
        num_to_flatten = int(len(kernels) * drop_percent / 100)
        kernels_to_flatten = kernels[:num_to_flatten]
        
        print(f"Flattening {num_to_flatten} kernels ({drop_percent}% of {len(kernels)} total)...")
        for kernel in tqdm(kernels_to_flatten):
            result_gdf = flatten(result_gdf, kernel, studied_attributes)
        
        # Save intermediate results if requested
        if save_intermediates:
            output_file = os.path.join(output_dir, f"pass_{pass_num + 1}.parquet")
            result_gdf.to_parquet(output_file)
            volatility_df = create_geodataframe_from_kernels(kernels)
            volatility_df.to_parquet(
                os.path.join(output_dir, f"pass_{pass_num + 1}_volatilities.parquet")
            )
            print(f"Saved intermediate result to {output_file}")
    
    # Save final result
    if save_intermediates:
        output_file = os.path.join(output_dir, "final_result.parquet")
        result_gdf.to_parquet(output_file)
        print(f"Saved final result to {output_file}")
    
    return result_gdf