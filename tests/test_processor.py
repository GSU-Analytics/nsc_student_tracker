# test_processor.py
import pandas as pd
import pytest
from pathlib import Path
from nsc_student_tracker import NSCDataProcessor

class TestNSCDataProcessor:
    """Tests for the NSCDataProcessor class."""
    
    def test_load_and_clean_data(self, mock_processor, tmp_path):
        """Test loading and cleaning of NSC data from a CSV file."""
        # Create a test CSV file with all required columns
        test_csv = tmp_path / "test_data.csv"
        test_data = pd.DataFrame({
            'First Name': ['John', 'Jane', 'NFN'],
            'Middle Initial': ['A', 'B', ''],
            'Last Name': ['Smith', 'Doe', 'NLN'],
            'Name Suffix': ['', '', ''],
            'Record Found Y/N': ['Y', 'Y', 'N'],
            'Search Date': ['20230101', '20230102', '20230103'],
            'Enrollment Begin': ['20220101', '20220102', ''],
            'Enrollment End': ['20230101', '20230102', ''],
            'Graduation Date': ['', '20230102', ''],
            'Enrollment CIP 1': ['110101', '260101', ''],
            'Enrollment CIP 2': ['', '', ''],
            'Degree CIP 1': ['', '260101', ''],
            'Degree CIP 2': ['', '', ''],
            'Degree CIP 3': ['', '', ''],
            'Degree CIP 4': ['', '', ''],
            'Requester Return Field': ['1000001.2020', '1000002.2020', '1000003.2020']
        })
        test_data.to_csv(test_csv, index=False)
        
        # Call the method
        result = mock_processor.load_and_clean_data(test_csv)
        
        # Assertions
        assert isinstance(result, pd.DataFrame)
        assert 'Search Date' in result.columns
        assert len(result) == 3
    
    def test_rename_columns(self, mock_processor, sample_nsc_data):
        """Test column renaming functionality."""
        # Call the method
        result = mock_processor.rename_columns(sample_nsc_data)
        
        # Assertions
        assert 'FN' in result.columns
        assert 'LN' in result.columns
        assert 'MI' in result.columns
        assert 'PIDM' in result.columns
        # Check if column renaming worked as expected
    
    def test_parse_degree_titles(self, mock_processor, sample_nsc_data):
        """Test parsing of degree titles."""
        # First rename columns to get the expected format
        renamed_df = mock_processor.rename_columns(sample_nsc_data.copy())
        
        # Filter graduates only
        graduates = renamed_df[renamed_df['Grad'] == 'Y'].copy()
        
        # Call the method
        result = mock_processor.parse_degree_titles(graduates)
        
        # Assertions
        assert 'Degree.Coded' in result.columns
        assert 'Degree.Bach' in result.columns
    
    def test_recode_first_non_gsu_term(self, mock_processor):
        """Test the recode_first_non_gsu_term method specifically."""
        # Create a simple DataFrame with the correct column names after renaming
        df = pd.DataFrame({
            'PIDM': [1000001, 1000002, 1000003],
            'Enroll.Term': ['202301', '202302', '202303'],
            'Coll.Code': ['001574', '002000', '003000']  # Ensure this is string type
        })
        
        # Make sure the column is a string type
        df['Coll.Code'] = df['Coll.Code'].astype(str)
        
        # Call the method directly
        result = mock_processor.recode_first_non_gsu_term(df, 'PIDM', 'Enroll.Term', 'Coll.Code')
        
        # Assertions
        assert 'First.NonGSU.Ind' in result.columns
        # First row is GSU (001574) so should have indicator 0
        assert result.iloc[0]['First.NonGSU.Ind'] == 0  
        # Other rows are non-GSU and should have indicator 1
        assert result.iloc[1]['First.NonGSU.Ind'] == 1

# Parametrized tests for specific functionality
@pytest.mark.parametrize("input_value,expected", [
    ('110101', '110101'),
    ('110101.0', '110101'),
    (110101, '110101'),
    ('', ''),
    (None, ''),
])
def test_clean_cip_code(mock_processor, input_value, expected):
    """Test clean_cip_code function with various inputs."""
    result = mock_processor.clean_cip_code(input_value)
    assert result == expected