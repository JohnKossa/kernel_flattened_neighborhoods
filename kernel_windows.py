class KernelWindow:
    """
    Represents a kernel window in GIS space.
    
    Attributes:
        x_min (float): Minimum longitude of the window
        x_max (float): Maximum longitude of the window
        y_min (float): Minimum latitude of the window
        y_max (float): Maximum latitude of the window
        volatility (float): Volatility score of the window
        subject_parcels (list): List of primary keys of contained parcel centroids
        subject_parcels_count (int): Count of parcels within the window
    """
    
    def __init__(self, x_min, x_max, y_min, y_max):
        """
        Initialize a kernel window with the given boundaries.
        
        Args:
            x_min (float): Minimum longitude of the window
            x_max (float): Maximum longitude of the window
            y_min (float): Minimum latitude of the window
            y_max (float): Maximum latitude of the window
        """
        self.x_min = x_min
        self.x_max = x_max
        self.y_min = y_min
        self.y_max = y_max
        self.volatility = None
        self.subject_parcels = []
        self.subject_parcels_count = 0
    
    def __repr__(self):
        """Return a string representation of the kernel window."""
        return (f"KernelWindow(x_min={self.x_min}, x_max={self.x_max}, "
                f"y_min={self.y_min}, y_max={self.y_max}, "
                f"volatility={self.volatility}, "
                f"subject_parcels_count={self.subject_parcels_count})")
    
    def contains_point(self, x, y):
        """
        Check if a point is within the kernel window.
        
        Args:
            x (float): Longitude of the point
            y (float): Latitude of the point
            
        Returns:
            bool: True if the point is within the window, False otherwise
        """
        return (self.x_min <= x <= self.x_max and 
                self.y_min <= y <= self.y_max)