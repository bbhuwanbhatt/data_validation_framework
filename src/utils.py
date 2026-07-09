"""Utility functions for data validation framework."""

import os
from pathlib import Path
from typing import Optional, Dict, Any
import yaml


def load_config(config_path: str = 'config/validation_config.yaml') -> Dict[str, Any]:
    """
    Load validation configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f) or {}
        return config
    except FileNotFoundError:
        # Return default configuration if file not found
        return {
            'comparison': {
                'case_sensitive': False,
                'ignore_whitespace': True,
                'null_as_empty': True
            },
            'reporting': {
                'max_discrepancies_shown': 100,
                'include_duplicates': True,
                'include_nulls': True
            }
        }


def get_csv_files(directory: str) -> Optional[str]:
    """
    Find the first CSV file in the given directory.
    
    Args:
        directory: Path to search for CSV files
        
    Returns:
        Path to CSV file or None if not found
    """
    if not os.path.isdir(directory):
        return None
    
    for file in os.listdir(directory):
        if file.endswith('.csv'):
            return os.path.join(directory, file)
    
    return None


def ensure_dir_exists(directory: str) -> None:
    """
    Create directory if it doesn't exist.
    
    Args:
        directory: Path to directory
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


def normalize_value(value: Any, config: Dict[str, Any]) -> str:
    """
    Normalize a value for comparison.
    
    Args:
        value: Value to normalize
        config: Configuration dictionary
        
    Returns:
        Normalized string value
    """
    if value is None or (isinstance(value, float) and value != value):  # NaN check
        return 'NULL'
    
    str_val = str(value).strip()
    
    if not config.get('comparison', {}).get('case_sensitive', False):
        str_val = str_val.lower()
    
    if config.get('comparison', {}).get('ignore_whitespace', True):
        str_val = ' '.join(str_val.split())
    
    return str_val
