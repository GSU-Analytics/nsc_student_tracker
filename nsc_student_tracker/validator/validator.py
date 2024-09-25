# validator/validator.py

import os
import re
from datetime import datetime

class Validator:
    """
    Validates the generated files according to NSC StudentTracker specifications.
    """

    def __init__(self):
        # Allowed report types
        self.allowed_report_types = ['CO', 'DA', 'PA', 'SE']

        # Define the required fields for validation
        self.required_student_detail = ['D1', 'Blank', 'First Name', 'Middle Initial', 'Last Name', 'Suffix', 'Date of Birth', 'Search Date', 'School Code/Branch', 'Branch Code']
        self.required_trailer = ['T1', 'Row Count']

    def validate_date(self, date_str):
        """
        Validates that the date string is in 'YYYYMMDD' format.

        Parameters:
        - date_str: str, the date string to validate.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if not.
        """
        try:
            datetime.strptime(date_str, '%Y%m%d')
            return True, ''
        except ValueError:
            return False, f"Invalid date format: '{date_str}'. Expected format is 'YYYYMMDD'."

    def validate_report_type(self, report_type):
        """
        Validates that the report type is one of the allowed types.

        Parameters:
        - report_type: str, the report type to validate.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if not.
        """
        if report_type in self.allowed_report_types:
            return True, ''
        else:
            return False, f"Invalid report type: '{report_type}'. Allowed values: {self.allowed_report_types}"

    def validate_header_row(self, row):
        """
        Validates the header row of the file.

        Parameters:
        - row: list, the header row split by tabs.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if not.
        """
        expected_header_length = 7  # We expect 7 fields in the header
        static_fields = ['H1', '001574', '00', 'Georgia State University', 'I']

        # Validate header length
        if len(row) != expected_header_length:
            return False, f"Header row length is incorrect. Expected {expected_header_length}, got {len(row)}"

        # Validate static fields: skip the 5th and 6th positions (date and report type)
        for i, field in enumerate(static_fields):
            if i < 4 and row[i] != field:  # Validate fields before the date and report type
                return False, f"Header field '{field}' is incorrect in position {i+1}. Expected '{field}', got '{row[i]}'."
            elif i == 4 and row[-1] != 'I':  # Validate the last field 'I'
                return False, f"Header field 'I' is incorrect. Expected 'I', got '{row[-1]}'."

        # Validate date format (in the 5th position)
        is_valid, error_message = self.validate_date(row[4])
        if not is_valid:
            return False, error_message

        # Validate report type (in the 6th position)
        is_valid, error_message = self.validate_report_type(row[5])
        if not is_valid:
            return False, error_message

        return True, ''

    def validate_student_row(self, row):
        """
        Validates a student detail row.

        Parameters:
        - row: list, the student detail row split by tabs.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if not.
        """
        required_indices = [2, 4, 6]  # Indices for required fields: First Name, Last Name, Date of Birth

        for index in required_indices:
            if index >= len(row) or not row[index].strip():
                field_name = self.required_student_detail[index]
                return False, f"Missing required field in student detail row: '{field_name}' at position {index+1}"

        return True, ''
    
    def validate_names(self, first_name, last_name):
        """
        Checks for non-alphabetic characters in the first and last name columns, allowing '-' and '.

        Parameters:
        - first_name: str, the first name to check.
        - last_name: str, the last name to check.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if invalid.
        """
        pattern = r"^[a-zA-Z\-']+$"  # Only allows alphabetic characters, hyphens, and apostrophes

        # Check first name
        if not re.match(pattern, first_name.strip()):  # Stripping potential leading/trailing whitespace
            return False, f"Invalid characters in First Name: '{first_name}'"
        
        # Check last name
        if not re.match(pattern, last_name.strip()):  # Stripping potential leading/trailing whitespace
            return False, f"Invalid characters in Last Name: '{last_name}'"

        return True, ''
    
    def validate_nln_nfn_names(self, first_name, last_name):
        """
        Validates the first and last name by checking for case-insensitive 'NFN' in the first name
        and 'NLN' in the last name.

        Parameters:
        - first_name: str, the first name to check.
        - last_name: str, the last name to check.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if invalid.
        """
        error_messages = []
        
        # Define patterns for 'NFN' in the first name and 'NLN' in the last name (case-insensitive)
        nfn_pattern = r'nfn'
        nln_pattern = r'nln'

        # Check for 'NFN' in the first name (case-insensitive)
        if re.search(nfn_pattern, first_name.strip(), re.IGNORECASE):
            error_messages.append(f"Invalid 'NFN' found in First Name: '{first_name}'")

        # Check for 'NLN' in the last name (case-insensitive)
        if re.search(nln_pattern, last_name.strip(), re.IGNORECASE):
            error_messages.append(f"Invalid 'NLN' found in Last Name: '{last_name}'")

        # If there are any error messages, return False with the messages concatenated
        if error_messages:
            return False, ' '.join(error_messages)

        # If neither 'NFN' nor 'NLN' is found, the names are valid
        return True, ''

    def validate_initial_and_suffix(self, middle_initial, suffix):
        """
        Checks for non-alphabetic characters in the middle initial and suffix columns.

        Parameters:
        - middle_initial: str, the middle initial to check.
        - suffix: str, the suffix to check.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if invalid.
        """
        if middle_initial and not middle_initial.isalpha():
            return False, f"Invalid characters in Middle Initial: '{middle_initial}'"
        if suffix and not suffix.isalpha():
            return False, f"Invalid characters in Suffix: '{suffix}'"

        return True, ''

    def validate_trailer_row(self, row, actual_row_count):
        """
        Validates the trailer row at the end of the file.

        Parameters:
        - row: list, the trailer row split by tabs.
        - actual_row_count: int, the number of student detail rows.

        Returns:
        - tuple: (bool, str), True if valid, False with an error message if not.
        """
        if len(row) != len(self.required_trailer):
            return False, f"Trailer row length is incorrect. Expected {len(self.required_trailer)}, got {len(row)}"
        
        try:
            expected_row_count = actual_row_count + 2  # Add 2 for header and trailer rows
            if int(row[1]) != expected_row_count:
                return False, f"Row count in trailer is incorrect. Expected {expected_row_count}, got {row[1]}"
        except ValueError:
            return False, f"Invalid row count in trailer: '{row[1]}' is not an integer."

        return True, ''

    def validate_file(self, filepath):
        """
        Validates the entire file and reports all errors found.

        Parameters:
        - filepath: str, the path to the file to validate.

        Returns:
        - tuple: (bool, list), where the bool indicates success or failure, and the list contains error messages.
        """
        error_messages = []

        with open(filepath, 'r', encoding='utf-8') as file:
            lines = file.readlines()

            if len(lines) < 2:
                error_messages.append(f"File '{filepath}' does not contain enough lines to be valid.")
            else:
                # Validate header row
                is_valid, error_message = self.validate_header_row(lines[0].strip().split('\t'))
                if not is_valid:
                    error_messages.append(error_message)

                # Validate student detail rows
                for i in range(1, len(lines) - 1):
                    student_row = lines[i].strip().split('\t')

                    # Validate individual student row
                    is_valid, error_message = self.validate_student_row(student_row)
                    if not is_valid:
                        error_messages.append(f"Error in line {i + 1}: {error_message}")

                    # Validate names (first name and last name)
                    is_valid, error_message = self.validate_names(student_row[2], student_row[4])  # 2 (First Name), 4 (Last Name)
                    if not is_valid:
                        error_messages.append(f"Error in line {i + 1}: {error_message}")

                    # Validate NFN and NLN in names
                    is_valid, error_message = self.validate_nln_nfn_names(student_row[2], student_row[4])  # 2 (First Name), 4 (Last Name)
                    if not is_valid:
                        error_messages.append(f"Error in line {i + 1}: {error_message}")

                    # Validate middle initial and suffix
                    is_valid, error_message = self.validate_initial_and_suffix(student_row[3], student_row[5])  # 3 (Middle Initial), 5 (Suffix)
                    if not is_valid:
                        error_messages.append(f"Error in line {i + 1}: {error_message}")

                # Validate trailer row
                is_valid, error_message = self.validate_trailer_row(lines[-1].strip().split('\t'), len(lines) - 2)
                if not is_valid:
                    error_messages.append(error_message)

        if error_messages:
            return False, error_messages
        else:
            return True, []

    def validate_files_in_folder(self, folder_path):
        """
        Validates all .txt files in the specified folder.

        Parameters:
        - folder_path: str, the path to the folder containing the files.

        Returns:
        - None
        """
        for filename in os.listdir(folder_path):
            if filename.endswith('.txt'):
                filepath = os.path.join(folder_path, filename)
                print(f"Validating file: '{filepath}'")

                is_valid, errors = self.validate_file(filepath)

                if is_valid:
                    print(f"File '{filepath}' is valid.\n")
                else:
                    print(f"Validation failed for file '{filepath}' with the following errors:")
                    print("\n".join(errors))
                    print()
