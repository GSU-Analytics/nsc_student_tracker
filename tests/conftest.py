# conftests.py

import os
import sys
import pytest
from os.path import abspath, dirname, join
from nsc_student_tracker import Validator

# This assumes that the conftest.py file is located in the 'tests' directory
current_dir = dirname(abspath(__file__))
tracker_dir = join(current_dir, '..', 'nsc_student_tracker')
sys.path.insert(0, tracker_dir)


@pytest.fixture
def validator():
    return Validator()

@pytest.fixture
def test_data_dir():
    # This assumes the test data is in a 'test_data' folder at the root level
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), 'test_data')

@pytest.fixture
def valid_file(test_data_dir):
    return os.path.join(test_data_dir, 'upload_sample_valid.txt')

@pytest.fixture
def invalid_file(test_data_dir):
    return os.path.join(test_data_dir, 'upload_sample_invalid.txt')
