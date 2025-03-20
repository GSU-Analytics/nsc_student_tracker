# test_validator.py

import pytest
from pathlib import Path
from nsc_student_tracker import Validator

class TestValidator:
    """Tests for the Validator class."""
    
    def test_validate_date(self, mock_validator):
        """Test date validation."""
        # Valid date
        valid, _ = mock_validator.validate_date('20250101')
        assert valid is True
        
        # Invalid date format
        valid, message = mock_validator.validate_date('2025-01-01')
        assert valid is False
        assert "Invalid date format" in message
        
        # Invalid date value
        valid, message = mock_validator.validate_date('20259999')
        assert valid is False
        assert "Invalid date format" in message
    
    def test_validate_report_type(self, mock_validator):
        """Test report type validation."""
        # Valid report types
        for report_type in ['SE', 'PA', 'CO', 'DA']:
            valid, _ = mock_validator.validate_report_type(report_type)
            assert valid is True
        
        # Invalid report type
        valid, message = mock_validator.validate_report_type('XX')
        assert valid is False
        assert "Invalid report type" in message
    
    def test_validate_header_row(self, mock_validator):
        """Test header row validation."""
        # Valid header
        valid_header = ['H1', '001574', '00', 'Georgia State University', '20250101', 'SE', 'I']
        valid, _ = mock_validator.validate_header_row(valid_header)
        assert valid is True
        
        # Invalid header (wrong length)
        invalid_header_length = ['H1', '001574', '00', 'Georgia State University', '20250101', 'SE']
        valid, message = mock_validator.validate_header_row(invalid_header_length)
        assert valid is False
        assert "Header row length is incorrect" in message
        
        # Invalid header (wrong static field)
        invalid_header_field = ['H2', '001574', '00', 'Georgia State University', '20250101', 'SE', 'I']
        valid, message = mock_validator.validate_header_row(invalid_header_field)
        assert valid is False
        assert "Header field 'H1' is incorrect" in message
    
    def test_validate_file_valid(self, mock_validator, sample_valid_upload_file):
        """Test validation of a valid file."""
        is_valid, errors = mock_validator.validate_file(sample_valid_upload_file)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_file_invalid(self, mock_validator, sample_invalid_upload_file):
        """Test validation of an invalid file."""
        is_valid, errors = mock_validator.validate_file(sample_invalid_upload_file)
        assert is_valid is False
        assert len(errors) > 0
        # Check for specific error messages
        error_texts = ' '.join(errors)
        assert "Invalid report type" in error_texts
        assert "NFN" in error_texts
        assert "NLN" in error_texts
        assert "Missing required field" in error_texts
    
    @pytest.mark.parametrize("first_name,last_name,expected_valid", [
        ('John', 'Smith', True),
        ('Mary-Ann', "O'Brien", True),
        ('John123', 'Smith', True),
        ('John', 'Smith123', True),
        ('NFN', 'Smith', False),
        ('John', 'NLN', False),
    ])
    def test_validate_nfn_nln_names(self, mock_validator, first_name, last_name, expected_valid):
        """Test name validation for NFN and NLN."""
        is_valid, _ = mock_validator.validate_nln_nfn_names(first_name, last_name)
        assert is_valid is expected_valid