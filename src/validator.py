"""Main data validation logic."""

import pandas as pd
import os
from typing import Dict, List, Any, Tuple, Optional
from src.report_generator import ReportGenerator
from src.utils import load_config, get_csv_files, normalize_value, ensure_dir_exists


class DataValidator:
    """Validate and compare source and target CSV files."""
    
    def __init__(self, source_dir: str, target_dir: str, config_path: Optional[str] = None):
        """
        Initialize the validator.
        
        Args:
            source_dir: Path to source directory containing source.csv
            target_dir: Path to target directory containing target.csv
            config_path: Optional path to configuration file
        """
        self.source_dir = source_dir
        self.target_dir = target_dir
        self.config = load_config(config_path) if config_path else load_config()
        
        self.source_df = None
        self.target_df = None
        self.results = {}
        self.summary = {}
    
    def validate(self) -> Dict[str, Any]:
        """
        Execute the complete validation pipeline.
        
        Returns:
            Dictionary containing validation results
        """
        # Load CSV files
        if not self._load_files():
            self.results['status'] = 'ERROR'
            self.results['error'] = 'Failed to load CSV files'
            return self.results
        
        # Perform validations
        self._validate_schema()
        self._validate_row_counts()
        self._validate_data()
        self._detect_duplicates()
        self._detect_nulls()
        
        # Determine overall status
        self._determine_status()
        
        # Generate summary
        self._generate_summary()
        
        return self.results
    
    def _load_files(self) -> bool:
        """
        Load source and target CSV files.
        
        Returns:
            True if both files loaded successfully, False otherwise
        """
        try:
            source_file = get_csv_files(self.source_dir)
            target_file = get_csv_files(self.target_dir)
            
            if not source_file or not target_file:
                print(f"Error: CSV files not found in {self.source_dir} or {self.target_dir}")
                return False
            
            self.source_df = pd.read_csv(source_file)
            self.target_df = pd.read_csv(target_file)
            
            self.results['source_file'] = source_file
            self.results['target_file'] = target_file
            self.results['source_row_count'] = len(self.source_df)
            self.results['target_row_count'] = len(self.target_df)
            
            return True
        except Exception as e:
            print(f"Error loading files: {str(e)}")
            self.results['error'] = str(e)
            return False
    
    def _validate_schema(self) -> None:
        """
        Validate that source and target have compatible schemas.
        """
        source_cols = set(self.source_df.columns)
        target_cols = set(self.target_df.columns)
        
        schema_diff = {}
        
        missing_in_target = source_cols - target_cols
        if missing_in_target:
            schema_diff['missing_in_target'] = list(missing_in_target)
        
        extra_in_target = target_cols - source_cols
        if extra_in_target:
            schema_diff['extra_in_target'] = list(extra_in_target)
        
        # Check data type mismatches for common columns
        common_cols = source_cols & target_cols
        dtype_mismatches = {}
        for col in common_cols:
            source_dtype = str(self.source_df[col].dtype)
            target_dtype = str(self.target_df[col].dtype)
            if source_dtype != target_dtype:
                dtype_mismatches[col] = (source_dtype, target_dtype)
        
        if dtype_mismatches:
            schema_diff['dtype_mismatches'] = dtype_mismatches
        
        if schema_diff:
            self.results['schema_differences'] = schema_diff
    
    def _validate_row_counts(self) -> None:
        """
        Validate row counts between source and target.
        """
        source_count = len(self.source_df)
        target_count = len(self.target_df)
        
        self.results['row_count_match'] = source_count == target_count
        if source_count != target_count:
            self.results['row_count_difference'] = target_count - source_count
    
    def _validate_data(self) -> None:
        """
        Validate data values between source and target.
        """
        # Only compare common columns
        common_cols = list(set(self.source_df.columns) & set(self.target_df.columns))
        
        if not common_cols:
            self.results['discrepancies'] = []
            self.results['matching_rows'] = 0
            self.results['mismatch_count'] = 0
            return
        
        # Compare minimum number of rows
        min_rows = min(len(self.source_df), len(self.target_df))
        
        discrepancies = []
        matching_count = 0
        
        for idx in range(min_rows):
            row_discrepancies = {}
            
            for col in common_cols:
                source_val = normalize_value(self.source_df.iloc[idx][col], self.config)
                target_val = normalize_value(self.target_df.iloc[idx][col], self.config)
                
                if source_val != target_val:
                    row_discrepancies[col] = (source_val, target_val)
            
            if row_discrepancies:
                discrepancies.append({
                    'row_index': idx,
                    'differences': row_discrepancies
                })
            else:
                matching_count += 1
        
        # Count extra rows as mismatches
        extra_rows = abs(len(self.source_df) - len(self.target_df))
        
        self.results['discrepancies'] = discrepancies
        self.results['matching_rows'] = matching_count
        self.results['mismatch_count'] = len(discrepancies) + extra_rows
    
    def _detect_duplicates(self) -> None:
        """
        Detect duplicate records in source and target.
        """
        if self.config.get('reporting', {}).get('include_duplicates', True):
            source_dups = self.source_df.duplicated().sum()
            target_dups = self.target_df.duplicated().sum()
            
            if source_dups > 0 or target_dups > 0:
                self.results['duplicates'] = [
                    f"Source: {source_dups} duplicate records",
                    f"Target: {target_dups} duplicate records"
                ]
    
    def _detect_nulls(self) -> None:
        """
        Detect null/missing values in source and target.
        """
        if self.config.get('reporting', {}).get('include_nulls', True):
            nulls = []
            
            for col in self.source_df.columns:
                source_nulls = self.source_df[col].isna().sum()
                target_nulls = self.target_df[col].isna().sum()
                
                if source_nulls > 0 or target_nulls > 0:
                    nulls.append((f"{col} (source: {source_nulls}, target: {target_nulls})", source_nulls + target_nulls))
            
            if nulls:
                self.results['nulls'] = nulls
    
    def _determine_status(self) -> None:
        """
        Determine overall validation status.
        """
        if 'error' in self.results:
            self.results['status'] = 'ERROR'
        elif (self.results.get('mismatch_count', 0) == 0 and 
              not self.results.get('schema_differences')):
            self.results['status'] = 'PASSED'
        else:
            self.results['status'] = 'FAILED'
    
    def _generate_summary(self) -> None:
        """
        Generate a summary dictionary.
        """
        self.summary = {
            'status': self.results.get('status'),
            'source_rows': self.results.get('source_row_count', 0),
            'target_rows': self.results.get('target_row_count', 0),
            'matching_rows': self.results.get('matching_rows', 0),
            'mismatches': self.results.get('mismatch_count', 0),
            'schema_issues': len(self.results.get('schema_differences', {})) > 0,
            'has_duplicates': len(self.results.get('duplicates', [])) > 0,
            'has_nulls': len(self.results.get('nulls', [])) > 0
        }
    
    def generate_report(self, output_path: str = 'validation_report.txt') -> None:
        """
        Generate and save validation report to file.
        
        Args:
            output_path: Path where report will be saved
        """
        ensure_dir_exists(os.path.dirname(output_path) or '.')
        
        report_gen = ReportGenerator(self.results)
        report_text = report_gen.generate_text_report()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"Report saved to: {output_path}")
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get validation summary.
        
        Returns:
            Summary dictionary
        """
        return self.summary
    
    def export_results(self, csv_path: str) -> None:
        """
        Export validation results to CSV.
        
        Args:
            csv_path: Path where CSV will be saved
        """
        ensure_dir_exists(os.path.dirname(csv_path) or '.')
        
        discrepancies = self.results.get('discrepancies', [])
        if not discrepancies:
            print("No discrepancies to export.")
            return
        
        export_data = []
        for disc in discrepancies:
            for col, (source_val, target_val) in disc.get('differences', {}).items():
                export_data.append({
                    'row_index': disc['row_index'],
                    'column': col,
                    'source_value': source_val,
                    'target_value': target_val
                })
        
        export_df = pd.DataFrame(export_data)
        export_df.to_csv(csv_path, index=False)
        
        print(f"Results exported to: {csv_path}")
