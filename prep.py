import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.geometry import Point

def ingest(file_path, primary_key=None):
    """
    Ingest a GIS file and prepare it for processing.
    
    Args:
        file_path (str): Path to the GIS file (gpkg, shapefile, or parquet)
        primary_key (str, optional): Name of the primary key field. If None, will use the index.
        
    Returns:
        gpd.GeoDataFrame: The loaded GeoDataFrame with added centroid information
        
    Raises:
        ValueError: If the file doesn't have geometry or at least one other attribute
    """
    # Load the file based on its extension
    file_ext = file_path.split('.')[-1].lower()
    
    if file_ext == 'parquet':
        gdf = gpd.read_parquet(file_path)
    elif file_ext in ['gpkg', 'shp']:
        gdf = gpd.read_file(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_ext}. Supported formats are: gpkg, shp, parquet")
    
    # Ensure the GeoDataFrame has geometry
    if not isinstance(gdf, gpd.GeoDataFrame) or 'geometry' not in gdf.columns:
        raise ValueError("Input file must have a geometry column")
    
    # Ensure there's at least one other field besides geometry
    if len(gdf.columns) < 2:
        raise ValueError("Input file must have at least one attribute besides geometry")
    
    # Set the primary key if provided, otherwise use the index
    if primary_key:
        if primary_key not in gdf.columns:
            raise ValueError(f"Primary key '{primary_key}' not found in the data")
        gdf = gdf.set_index(primary_key)
    else:
        # If no primary key is provided, ensure the index is unique
        if not gdf.index.is_unique:
            gdf = gdf.reset_index(drop=True)
    
    # Extract centroids
    gdf['centroid'] = gdf.geometry.centroid
    gdf['centroid_x'] = gdf.centroid.x
    gdf['centroid_y'] = gdf.centroid.y
    
    # Calculate circumscribed radius (approximation)
    gdf['area'] = gdf.geometry.area
    gdf['circumscribed_radius'] = np.sqrt(gdf.area / np.pi)
    
    return gdf

def normalize(gdf, fields):
    """
    Normalize the specified fields to a 0-100 range.
    
    Args:
        gdf (gpd.GeoDataFrame): The GeoDataFrame to normalize
        fields (list): List of field names to normalize
        
    Returns:
        gpd.GeoDataFrame: The GeoDataFrame with normalized fields
        
    Raises:
        ValueError: If a field is not found in the GeoDataFrame
    """
    normalized_gdf = gdf.copy()
    dummy_keys = []
    for field in fields:
        if field not in normalized_gdf.columns:
            raise ValueError(f"Field '{field}' not found in the data")
        
        if pd.api.types.is_numeric_dtype(normalized_gdf[field]):
            # Normalize numeric fields to 0-100 range
            min_val = normalized_gdf[field].min()
            max_val = normalized_gdf[field].max()
            
            if min_val == max_val:
                # If all values are the same, set to 50 (middle of range)
                normalized_gdf[field] = 50
            else:
                # Scale to 0-100
                normalized_gdf[field] = 100 * (normalized_gdf[field] - min_val) / (max_val - min_val)
        else:
            # Create dummy variables for categorical fields
            dummies = pd.get_dummies(normalized_gdf[field], prefix=field)
            dummy_keys.extend(dummies.columns)
            
            # Scale to 0-100 (0 or 100 in this case)
            dummies = dummies * 100
            
            # Add the dummy columns to the GeoDataFrame
            normalized_gdf = pd.concat([normalized_gdf, dummies], axis=1)
    
    return normalized_gdf, dummy_keys