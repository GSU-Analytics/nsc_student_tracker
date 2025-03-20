# conftest.py
import os
import sys
import pandas as pd
import pytest
from pathlib import Path

parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

# Define constants for test paths
TEST_DATA_DIR = Path(__file__).parent / "test_data"
FIXTURE_DIR = Path(__file__).parent / "fixtures"

@pytest.fixture
def test_data_dir():
    """Return the path to the test data directory."""
    return TEST_DATA_DIR

@pytest.fixture
def fixture_dir():
    """Return the path to the fixtures directory."""
    return FIXTURE_DIR

@pytest.fixture
def sample_nsc_data():
    """
    Create a sample DataFrame that mimics NSC data format for testing.
    
    Returns:
        pandas.DataFrame: A DataFrame with sample NSC data.
    """
    data = {
        'First Name': ['John', 'Jane', 'NFN', 'Mike', 'Sarah'],
        'Middle Initial': ['A', 'B', 'C', '1', '.'],
        'Last Name': ['Smith', 'Doe', 'NLN', 'Johnson', 'Williams'],
        'Name Suffix': ['Jr', 'Invalid', 'III', '123', ''],
        'Record Found Y/N': ['Y', 'Y', 'N', 'Y', 'Y'],
        'Search Date': ['20230101', '20230102', '20230103', '20230104', '20230105'],
        'College Code/Branch': ['001574', '002000', '003000', '004000', '005000'],
        'College Name': ['Georgia State University', 'Other College', 'Another College', 'Yet Another College', 'Last College'],
        'College State': ['GA', 'NY', 'CA', 'TX', 'FL'],
        '2 year / 4 year': ['4', '2', '4', '2', '4'],
        'Public / Private': ['Public', 'Private', 'Public', 'Private', 'Public'],
        'Enrollment Begin': ['20220101', '20220102', '20220103', '20220104', '20220105'],
        'Enrollment End': ['20230101', '20230102', '20230103', '20230104', '20230105'],
        'Enrollment Status': ['F', 'H', 'W', 'A', 'L'],
        'Class Level': ['F', 'S', 'J', 'R', 'G'],
        'Enrollment Major 1': ['Computer Science', 'Biology', 'Math', 'Physics', 'Chemistry'],
        'Enrollment CIP 1': ['110101', '260101', '270101', '400801', '400501'],
        'Enrollment Major 2': ['', '', '', '', ''],
        'Enrollment CIP 2': ['', '', '', '', ''],
        'Graduated?': ['N', 'Y', 'N', 'Y', 'N'],
        'Graduation Date': ['', '20230102', '', '20230104', ''],
        'Degree Title': ['', 'BACHELOR OF SCIENCE', '', 'MASTER OF ARTS', ''],
        'Degree Major 1': ['', 'Biology', '', 'English', ''],
        'Degree CIP 1': ['', '260101', '', '230101', ''],
        'Degree Major 2': ['', '', '', '', ''],
        'Degree CIP 2': ['', '', '', '', ''],
        'Degree Major 3': ['', '', '', '', ''],
        'Degree CIP 3': ['', '', '', '', ''],
        'Degree Major 4': ['', '', '', '', ''],
        'Degree CIP 4': ['', '', '', '', ''],
        'College Sequence': ['1', '2', '3', '4', '5'],
        'Requester Return Field': ['1000001.2020', '1000002.2020', '1000003.2020', '1000004.2020', '1000005.2020'],
    }
    return pd.DataFrame(data)

@pytest.fixture
def sample_valid_upload_file(tmp_path):
    """
    Create a sample valid upload file for testing the validator.
    
    Args:
        tmp_path: pytest fixture that provides a temporary directory

    Returns:
        Path: Path to the temporary valid upload file
    """
    file_path = tmp_path / "valid_upload.txt"
    
    # Create a sample file with valid format
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("H1\t001574\t00\tGeorgia State University\t20250101\tSE\tI\n")
        f.write("D1\t\tJohn\tA\tSmith\t\t19900101\t20250101\t001574\t00\n")
        f.write("D1\t\tJane\tB\tDoe\tJr\t19910202\t20250101\t001574\t00\n")
        f.write("D1\t\tRobert\tC\tJones\tSr\t19920303\t20250101\t001574\t00\n")
        f.write("T1\t5\n")
        
    return file_path

@pytest.fixture
def sample_invalid_upload_file(tmp_path):
    """
    Create a sample invalid upload file for testing the validator.
    
    Args:
        tmp_path: pytest fixture that provides a temporary directory

    Returns:
        Path: Path to the temporary invalid upload file
    """
    file_path = tmp_path / "invalid_upload.txt"
    
    # Create a sample file with invalid format (NFN in first name, NLN in last name, wrong date format)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("H1\t001574\t00\tGeorgia State University\t20250101\tXX\tI\n")  # Invalid report type
        f.write("D1\t\tNFN\tA\tSmith\t\t19900101\t20250101\t001574\t00\n")     # NFN in first name
        f.write("D1\t\tJane\tB\tNLN\tJr\t19910202\t20250101\t001574\t00\n")    # NLN in last name
        f.write("D1\t\t\tC\tJones\tSr\t19920303\t20250101\t001574\t00\n")      # Missing first name
        f.write("T1\t3\n")  # Wrong row count
        
    return file_path

@pytest.fixture
def mock_processor():
    """Create a mock of the NSCDataProcessor for testing."""
    from nsc_student_tracker import NSCDataProcessor
    return NSCDataProcessor()

@pytest.fixture
def mock_validator():
    """Create a mock of the Validator for testing."""
    from nsc_student_tracker import Validator
    return Validator()

@pytest.fixture
def expected_clean_data():
    """Return expected cleaned data for testing the DataCleaner."""
    # Create a sample of expected cleaned data for comparison in tests
    data = {
        # Add expected cleaned data here
    }
    return pd.DataFrame(data)

# Add more fixtures as needed for specific test cases