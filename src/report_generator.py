"""Report generation for validation results."""

from typing import Dict, List, Any, Tuple
from datetime import datetime


class ReportGenerator:
    """Generate formatted validation reports."""
    
    def __init__(self, validation_results: Dict[str, Any]):
        """
        Initialize report generator.
        
        Args:
            validation_results: Dictionary containing validation results
        """
        self.results = validation_results
        self.timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def generate_text_report(self) -> str:
        """
        Generate a formatted text report.
        
        Returns:
            Formatted report string
        """
        lines = []
        lines.append('=' * 80)
        lines.append('DATA VALIDATION REPORT')
        lines.append(f'Generated: {self.timestamp}')
        lines.append('=' * 80)
        lines.append('')
        
        # Summary section
        lines.extend(self._format_summary())
        lines.append('')
        
        # Schema differences
        if self.results.get('schema_differences'):
            lines.extend(self._format_schema_differences())
            lines.append('')
        
        # Row count analysis
        lines.extend(self._format_row_count())
        lines.append('')
        
        # Data quality issues
        if self.results.get('duplicates') or self.results.get('nulls'):
            lines.extend(self._format_data_quality())
            lines.append('')
        
        # Discrepancies
        if self.results.get('discrepancies'):
            lines.extend(self._format_discrepancies())
            lines.append('')
        
        # Conclusion
        lines.extend(self._format_conclusion())
        lines.append('=' * 80)
        
        return '\n'.join(lines)
    
    def _format_summary(self) -> List[str]:
        """Format summary section."""
        lines = ['SUMMARY']
        lines.append('-' * 80)
        lines.append(f"Source File: {self.results.get('source_file', 'N/A')}")
        lines.append(f"Target File: {self.results.get('target_file', 'N/A')}")
        lines.append(f"Source Rows: {self.results.get('source_row_count', 0)}")
        lines.append(f"Target Rows: {self.results.get('target_row_count', 0)}")
        lines.append(f"Matching Rows: {self.results.get('matching_rows', 0)}")
        lines.append(f"Mismatched Rows: {self.results.get('mismatch_count', 0)}")
        lines.append(f"Validation Status: {self.results.get('status', 'UNKNOWN')}")
        return lines
    
    def _format_schema_differences(self) -> List[str]:
        """Format schema differences section."""
        lines = ['SCHEMA DIFFERENCES']
        lines.append('-' * 80)
        diffs = self.results.get('schema_differences', {})
        
        if diffs.get('missing_in_target'):
            lines.append(f"Columns missing in target: {', '.join(diffs['missing_in_target'])}")
        
        if diffs.get('extra_in_target'):
            lines.append(f"Extra columns in target: {', '.join(diffs['extra_in_target'])}")
        
        if diffs.get('dtype_mismatches'):
            lines.append('Data type mismatches:')
            for col, (source_type, target_type) in diffs['dtype_mismatches'].items():
                lines.append(f"  {col}: {source_type} -> {target_type}")
        
        return lines
    
    def _format_row_count(self) -> List[str]:
        """Format row count analysis."""
        lines = ['ROW COUNT ANALYSIS']
        lines.append('-' * 80)
        source_count = self.results.get('source_row_count', 0)
        target_count = self.results.get('target_row_count', 0)
        difference = target_count - source_count
        
        lines.append(f"Source total rows: {source_count}")
        lines.append(f"Target total rows: {target_count}")
        
        if difference > 0:
            lines.append(f"Target has {difference} extra row(s)")
        elif difference < 0:
            lines.append(f"Target is missing {abs(difference)} row(s)")
        else:
            lines.append("Row counts match")
        
        return lines
    
    def _format_data_quality(self) -> List[str]:
        """Format data quality issues."""
        lines = ['DATA QUALITY ISSUES']
        lines.append('-' * 80)
        
        duplicates = self.results.get('duplicates', [])
        if duplicates:
            lines.append(f"Duplicate records found: {len(duplicates)}")
            for dup in duplicates[:5]:  # Show first 5
                lines.append(f"  {dup}")
            if len(duplicates) > 5:
                lines.append(f"  ... and {len(duplicates) - 5} more")
        
        nulls = self.results.get('nulls', [])
        if nulls:
            lines.append(f"Records with null values: {len(nulls)}")
            for col, count in nulls[:5]:
                lines.append(f"  Column '{col}': {count} null values")
        
        return lines
    
    def _format_discrepancies(self) -> List[str]:
        """Format detailed discrepancies."""
        lines = ['DETAILED DISCREPANCIES']
        lines.append('-' * 80)
        discrepancies = self.results.get('discrepancies', [])
        max_shown = 10
        
        for i, disc in enumerate(discrepancies[:max_shown]):
            lines.append(f"\nDiscrepancy {i+1}:")
            lines.append(f"  Row Index: {disc.get('row_index', 'N/A')}")
            for col, (source_val, target_val) in disc.get('differences', {}).items():
                lines.append(f"  Column '{col}': '{source_val}' -> '{target_val}'")
        
        if len(discrepancies) > max_shown:
            lines.append(f"\n... and {len(discrepancies) - max_shown} more discrepancies")
        
        return lines
    
    def _format_conclusion(self) -> List[str]:
        """Format conclusion section."""
        lines = ['CONCLUSION']
        lines.append('-' * 80)
        status = self.results.get('status', 'UNKNOWN')
        mismatch_count = self.results.get('mismatch_count', 0)
        
        if status == 'PASSED':
            lines.append("✓ Validation PASSED: Source and target match completely.")
        else:
            lines.append(f"✗ Validation FAILED: {mismatch_count} discrepancies found.")
            lines.append("  Please review the differences above and take corrective action.")
        
        return lines
