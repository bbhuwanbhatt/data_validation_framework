"""Unit tests for DataValidator."""

import pytest
import pandas as pd
import os
from src.validator import DataValidator


class TestDataValidator:
    """Test suite for DataValidator class."""
    
    @pytest.fixture
    def validator(self):
        """Create validator instance with test data."""
        return DataValidator('data/source', 'data/target')
    
    def test_validator_initialization(self, validator):
        """Test validator initialization."""
        assert validator.source_dir == 'data/source'
        assert validator.target_dir == 'data/target'
        assert validator.config is not None
    
    def test_load_files(self, validator):
        """Test loading CSV files."""
        success = validator._load_files()
        assert success
        assert validator.source_df is not None
        assert validator.target_df is not None
    
    def test_validate_execution(self, validator):
        """Test complete validation run."""
        results = validator.validate()
        assert results is not None
        assert 'status' in results
        assert 'source_row_count' in results
        assert 'target_row_count' in results
    
    def test_validation_status(self, validator):
        """Test validation status determination."""
        validator.validate()
        assert validator.results['status'] in ['PASSED', 'FAILED', 'ERROR']
    
    def test_summary_generation(self, validator):
        """Test summary generation."""
        validator.validate()
        summary = validator.get_summary()
        assert 'status' in summary
        assert 'source_rows' in summary
        assert 'target_rows' in summary
        assert 'matching_rows' in summary
        assert 'mismatches' in summary
    
    def test_report_generation(self, validator, tmp_path):
        """Test report file generation."""
        validator.validate()
        report_path = tmp_path / "report.txt"
        validator.generate_report(str(report_path))
        assert report_path.exists()
        with open(report_path) as f:
            content = f.read()
            assert 'DATA VALIDATION REPORT' in content
    
    def test_results_export(self, validator, tmp_path):
        """Test exporting results to CSV."""
        validator.validate()
        if validator.results.get('discrepancies'):
            export_path = tmp_path / "discrepancies.csv"
            validator.export_results(str(export_path))
            assert export_path.exists()
