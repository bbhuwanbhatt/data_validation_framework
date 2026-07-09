"""Unit tests for ReportGenerator."""

import pytest
from src.report_generator import ReportGenerator


class TestReportGenerator:
    """Test suite for ReportGenerator class."""
    
    @pytest.fixture
    def sample_results(self):
        """Create sample validation results."""
        return {
            'source_file': '/path/to/source.csv',
            'target_file': '/path/to/target.csv',
            'source_row_count': 100,
            'target_row_count': 100,
            'matching_rows': 95,
            'mismatch_count': 5,
            'status': 'FAILED',
            'discrepancies': [
                {
                    'row_index': 0,
                    'differences': {'age': ('30', '31')}
                }
            ]
        }
    
    def test_report_generator_initialization(self, sample_results):
        """Test report generator initialization."""
        gen = ReportGenerator(sample_results)
        assert gen.results == sample_results
        assert gen.timestamp is not None
    
    def test_text_report_generation(self, sample_results):
        """Test text report generation."""
        gen = ReportGenerator(sample_results)
        report = gen.generate_text_report()
        
        assert isinstance(report, str)
        assert 'DATA VALIDATION REPORT' in report
        assert 'SUMMARY' in report
        assert 'FAILED' in report or 'PASSED' in report
    
    def test_report_contains_summary(self, sample_results):
        """Test that report contains summary information."""
        gen = ReportGenerator(sample_results)
        report = gen.generate_text_report()
        
        assert 'Source Rows: 100' in report
        assert 'Target Rows: 100' in report
