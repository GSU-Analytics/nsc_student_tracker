# validate_upload_file.py

"""
This script demonstrates how to use the Validator class from the nsc_student_tracker package
to validate an NSC data file in the uploads directory.

Functionality:
- Takes a file from the uploads directory.
- Uses the Validator class to check if the file is valid.
- Reports the result of the validation, including any errors found.

Usage:
1. Ensure that the file to be validated is present in the uploads directory or the specified folder.
2. Run the script, and it will validate the specified file.

Example:
python validate_upload_file.py --file-name upload_sample.txt --upload-dir ./uploads
"""

import os
import argparse
from dotenv import load_dotenv
from nsc_student_tracker import Validator

load_dotenv()

def main(file_name, upload_dir):
    # Construct the full file path
    filepath = os.path.join(upload_dir, file_name)

    # Check if the file exists
    if not os.path.isfile(filepath):
        print(f"Error: File '{filepath}' does not exist.")
        return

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
    parser = argparse.ArgumentParser(description="Validate an NSC data file in the specified uploads directory.")
    parser.add_argument(
        "--file-name",
        type=str,
        required=True,
        help="The name of the file to validate in the uploads directory."
    )
    parser.add_argument(
        "--upload-dir",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_REQUEST_DIR") or "./uploads"),
        help="The directory containing the file to validate. Defaults to $NSC_REQUEST_DIR, or './uploads'."
    )
    args = parser.parse_args()

    main(args.file_name, args.upload_dir)
