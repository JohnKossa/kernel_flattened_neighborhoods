import pandas as pd
import numpy as np
from shapely.geometry import Point, box

def get_intersections(gdf, kernel):
    """
    Find parcels whose centroids are within the kernel window.
    
    Args:
        gdf (gpd.GeoDataFrame): The GeoDataFrame containing parcels
        kernel (KernelWindow): The kernel window to check for intersections
        
    Returns:
        KernelWindow: The kernel window with updated subject_parcels and subject_parcels_count
    """
    # Create a copy of the kernel to avoid modifying the original
    updated_kernel = kernel
    
    # Create a bounding box for the kernel
    kernel_box = box(kernel.x_min, kernel.y_min, kernel.x_max, kernel.y_max)
    
    # Find parcels whose centroids are within the kernel
    mask = gdf.apply(
        lambda row: kernel.contains_point(row['centroid_x'], row['centroid_y']),
        axis=1
    )
    
    # Get the indices (primary keys) of the parcels within the kernel
    subject_parcels = gdf[mask].index.tolist()
    
    # Update the kernel
    updated_kernel.subject_parcels = subject_parcels
    updated_kernel.subject_parcels_count = len(subject_parcels)
    
    return updated_kernel

def get_volatilities(gdf, kernel, attributes):
    """
    Calculate the volatility score for a kernel window.
    
    Args:
        gdf (gpd.GeoDataFrame): The GeoDataFrame containing parcels
        kernel (KernelWindow): The kernel window to calculate volatility for
        attributes (list): List of attribute names to include in volatility calculation
        
    Returns:
        KernelWindow: The kernel window with updated volatility score
        
    Raises:
        ValueError: If an attribute is not found in the GeoDataFrame
    """
    # Create a copy of the kernel to avoid modifying the original
    updated_kernel = kernel
    
    # If there are no parcels or only one parcel in the kernel, volatility is 0
    if updated_kernel.subject_parcels_count <= 1:
        updated_kernel.volatility = 0
        return updated_kernel
    
    # Get the parcels within the kernel
    parcels = gdf.loc[updated_kernel.subject_parcels]
    
    # Calculate the median of each attribute
    medians = {}
    for attr in attributes:
        if attr not in parcels.columns:
            raise ValueError(f"Attribute '{attr}' not found in the data")
        medians[attr] = parcels[attr].median()
    
    # Calculate the sum of squares of differences from the medians
    volatility = 0
    for _, parcel in parcels.iterrows():
        parcel_volatility = 0
        for attr in attributes:
            parcel_volatility += (parcel[attr] - medians[attr]) ** 2
        volatility += parcel_volatility
    
    # Update the kernel
    updated_kernel.volatility = volatility
    
    return updated_kernel

def flatten(gdf, kernel, attributes):
    """
    Flatten parcels within a kernel window by assigning the median value of each attribute.
    
    Args:
        gdf (gpd.GeoDataFrame): The GeoDataFrame containing parcels
        kernel (KernelWindow): The kernel window containing parcels to flatten
        attributes (list): List of attribute names to flatten
        
    Returns:
        gpd.GeoDataFrame: The updated GeoDataFrame with flattened attributes
        
    Raises:
        ValueError: If an attribute is not found in the GeoDataFrame
    """
    # If there are no parcels or only one parcel in the kernel, nothing to flatten
    if kernel.subject_parcels_count <= 1:
        return gdf
    
    # Get the parcels within the kernel
    parcels = gdf.loc[kernel.subject_parcels]
    
    # Calculate the median of each attribute
    for attr in attributes:
        if attr not in parcels.columns:
            raise ValueError(f"Attribute '{attr}' not found in the data")
        median = parcels[attr].median()
        
        # Assign the median to all parcels in the kernel
        gdf.loc[kernel.subject_parcels, attr] = median
    
    return gdf