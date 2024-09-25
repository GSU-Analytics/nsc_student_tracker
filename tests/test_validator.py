import pytest

# Test for validate_date
def test_validate_date_valid(validator):
    is_valid, error_message = validator.validate_date('20230816')
    assert is_valid == True
    assert error_message == ''

def test_validate_date_invalid(validator):
    is_valid, error_message = validator.validate_date('20230816invalid')
    assert is_valid == False
    assert "Invalid date format" in error_message

# Test for validate_report_type
def test_validate_report_type_valid(validator):
    is_valid, error_message = validator.validate_report_type('SE')
    assert is_valid == True
    assert error_message == ''

def test_validate_report_type_invalid(validator):
    is_valid, error_message = validator.validate_report_type('XX')
    assert is_valid == False
    assert "Invalid report type" in error_message

# Test for validate_header_row
def test_validate_header_row_valid(validator):
    row = ['H1', '001574', '00', 'Georgia State University', '20230816', 'SE', 'I']
    is_valid, error_message = validator.validate_header_row(row)
    assert is_valid == True
    assert error_message == ''

def test_validate_header_row_invalid_length(validator):
    row = ['H1', '001574', '00', 'Georgia State University', '20230816']
    is_valid, error_message = validator.validate_header_row(row)
    assert is_valid == False
    assert "Header row length is incorrect" in error_message

# Test for validate_student_row
def test_validate_student_row_valid(validator):
    row = ['D1', '', 'John', 'M', 'Doe', '', '19900101', '20230801', '001574', '00']
    is_valid, error_message = validator.validate_student_row(row)
    assert is_valid == True
    assert error_message == ''

def test_validate_student_row_missing_field(validator):
    row = ['D1', '', '', 'M', 'Doe', '', '19900101', '20230801', '001574', '00']
    is_valid, error_message = validator.validate_student_row(row)
    assert is_valid == False
    assert "Missing required field" in error_message

# Test for validate_names
def test_validate_names_valid(validator):
    is_valid, error_message = validator.validate_names('John', 'Doe')
    assert is_valid == True
    assert error_message == ''

def test_validate_names_invalid(validator):
    is_valid, error_message = validator.validate_names('Jo@hn', 'Do$e')
    assert is_valid == False
    assert "Invalid characters in First Name" in error_message

# Test for validate_nln_nfn_names
def test_validate_nln_nfn_names_valid(validator):
    """
    Test that validates first and last names that do not contain 'NFN' or 'NLN'.
    """
    is_valid, error_message = validator.validate_nln_nfn_names('John', 'Doe')
    assert is_valid == True
    assert error_message == ''

def test_validate_nln_nfn_names_invalid_first_name(validator):
    """
    Test that invalidates a first name containing 'NFN' (case insensitive).
    """
    is_valid, error_message = validator.validate_nln_nfn_names('Nfn', 'Doe')
    assert is_valid == False
    assert "Invalid 'NFN' found in First Name" in error_message

def test_validate_nln_nfn_names_invalid_last_name(validator):
    """
    Test that invalidates a last name containing 'NLN' (case insensitive).
    """
    is_valid, error_message = validator.validate_nln_nfn_names('John', 'Nln')
    assert is_valid == False
    assert "Invalid 'NLN' found in Last Name" in error_message

def test_validate_nln_nfn_names_both_invalid(validator):
    """
    Test that invalidates both a first name containing 'NFN' and a last name containing 'NLN'.
    """
    is_valid, error_message = validator.validate_nln_nfn_names('Nfn', 'Nln')
    assert is_valid == False
    assert "Invalid 'NFN' found in First Name" in error_message
    assert "Invalid 'NLN' found in Last Name" in error_message

# Test for validate_initial_and_suffix
def test_validate_initial_and_suffix_valid(validator):
    is_valid, error_message = validator.validate_initial_and_suffix('M', '')
    assert is_valid == True
    assert error_message == ''

def test_validate_initial_and_suffix_invalid(validator):
    is_valid, error_message = validator.validate_initial_and_suffix('M$', 'Jr.')
    assert is_valid == False
    assert "Invalid characters in Middle Initial" in error_message

# Test for validate_trailer_row
def test_validate_trailer_row_valid(validator):
    row = ['T1', '17']
    actual_row_count = 15
    is_valid, error_message = validator.validate_trailer_row(row, actual_row_count)
    assert is_valid == True
    assert error_message == ''

def test_validate_trailer_row_invalid_count(validator):
    row = ['T1', '10']
    actual_row_count = 15
    is_valid, error_message = validator.validate_trailer_row(row, actual_row_count)
    assert is_valid == False
    assert "Row count in trailer is incorrect" in error_message

def test_validate_trailer_row_invalid_format(validator):
    row = ['T1', 'invalid']
    actual_row_count = 15
    is_valid, error_message = validator.validate_trailer_row(row, actual_row_count)
    assert is_valid == False
    assert "Invalid row count in trailer" in error_message

def test_valid_file(validator, valid_file):
    """
    Test validation of a valid file. It should return True and an empty error list.
    """
    is_valid, errors = validator.validate_file(valid_file)
    
    assert is_valid == True
    assert len(errors) == 0

def test_invalid_file(validator, invalid_file):
    """
    Test validation of an invalid file. It should return False and provide error messages.
    """
    is_valid, errors = validator.validate_file(invalid_file)
    
    assert is_valid == False
    assert len(errors) > 0
    assert "Invalid characters" in errors[0]  # Example: Checking for a specific error message
