import numpy as np
from kernel_windows import KernelWindow
import geopandas as gpd
import shapely.geometry as sg
from shapely.geometry import box

def generate_kernels(min_lon, max_lon, min_lat, max_lat, num_divisions, offset_right=False, offset_down=False):
    """
    Generate a list of kernel windows that tile the specified geographic area.
    
    Args:
        min_lon (float): Minimum longitude of the area
        max_lon (float): Maximum longitude of the area
        min_lat (float): Minimum latitude of the area
        max_lat (float): Maximum latitude of the area
        num_divisions (int): Number of divisions along each axis
        offset_right (bool, optional): Whether to offset kernels to the right by half their width. Defaults to False.
        offset_down (bool, optional): Whether to offset kernels down by half their height. Defaults to False.
        
    Returns:
        list: List of KernelWindow objects that tile the area
    """
    # Calculate the width and height of each kernel
    width = (max_lon - min_lon) / num_divisions
    height = (max_lat - min_lat) / num_divisions
    
    # Calculate the offset if needed
    x_offset = width / 2 if offset_right else 0
    y_offset = height / 2 if offset_down else 0
    
    kernels = []
    
    # Generate the grid of kernels
    for i in range(num_divisions):
        for j in range(num_divisions):
            x_min = min_lon + i * width + x_offset
            x_max = min_lon + (i + 1) * width + x_offset
            y_min = min_lat + j * height + y_offset
            y_max = min_lat + (j + 1) * height + y_offset
            
            # Ensure we don't exceed the boundaries
            x_min = max(min_lon, x_min)
            x_max = min(max_lon, x_max)
            y_min = max(min_lat, y_min)
            y_max = min(max_lat, y_max)
            
            # Create and add the kernel window
            kernel = KernelWindow(x_min, x_max, y_min, y_max)
            kernels.append(kernel)
    
    return kernels

def generate_all_kernel_sets(min_lon, max_lon, min_lat, max_lat, num_divisions):
    """
    Generate all four sets of kernel windows (top-left, top-right, bottom-left, bottom-right).
    
    Args:
        min_lon (float): Minimum longitude of the area
        max_lon (float): Maximum longitude of the area
        min_lat (float): Minimum latitude of the area
        max_lat (float): Maximum latitude of the area
        num_divisions (int): Number of divisions along each axis
        
    Returns:
        dict: Dictionary containing all four sets of kernel windows
    """
    kernel_sets = {
        'top_left': generate_kernels(min_lon, max_lon, min_lat, max_lat, num_divisions, False, False),
        'top_right': generate_kernels(min_lon, max_lon, min_lat, max_lat, num_divisions, True, False),
        'bottom_left': generate_kernels(min_lon, max_lon, min_lat, max_lat, num_divisions, False, True),
        'bottom_right': generate_kernels(min_lon, max_lon, min_lat, max_lat, num_divisions, True, True)
    }
    
    return kernel_sets



def create_geodataframe_from_kernels(kernel_windows):
    """
    Generate a GeoDataFrame from a list of kernel_window objects.

    Parameters:
        kernel_windows: List of kernel_window objects (assumed to have geometry data and volatility attribute)

    Returns:
        A GeoDataFrame containing geometries and volatility values.
    """
    geometries = []
    volatilities = []
    for kw in kernel_windows:
        # Extract bounding box coordinates from kernel_window object
        x_min, x_max, y_min, y_max = kw.x_min, kw.x_max, kw.y_min, kw.y_max
        geometry = box(x_min, y_min, x_max, y_max)
        geometries.append(geometry)
        volatilities.append(kw.volatility)  # Extract volatility from the object

    # Create GeoDataFrame
    gdf = gpd.GeoDataFrame({
        'geometry': geometries,
        'volatility': volatilities
    })

    return gdf

