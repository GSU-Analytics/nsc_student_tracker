"""
validate_upload_file.py

This script demonstrates how to use the Validator class from the nsc_student_tracker package
to validate an NSC data file in the uploads directory.

Functionality:
- Takes a file from the uploads directory.
- Uses the Validator class to check if the file is valid.
- Reports the result of the validation, including any errors found.

Usage:
1. Ensure that the file to be validated is present in the uploads directory.
2. Run the script, and it will validate the specified file.

Example:
To validate a file named 'upload_sample.txt' in the uploads directory, set the 'filename'
variable to the correct file name and run the script.
"""

import os
from nsc_student_tracker import Validator

def main():
    # Define the upload directory and file name to validate
    upload_dir = "./uploads"
    filename = "upload_sample_invalid.txt"  # Replace with your file name
    filepath = os.path.join(upload_dir, filename)

    # Initialize the validator
    validator = Validator()

    # Validate the file
    print(f"Validating file: {filepath}")
    is_valid, errors = validator.validate_file(filepath)

    # Print validation results
    if is_valid:
        print(f"File '{filepath}' is valid.")
    else:
        print(f"File '{filepath}' is invalid.")
        print("Validation failed with the following errors:")
        for error in errors:
            print(f"- {error}")

if __name__ == "__main__":
    main()
