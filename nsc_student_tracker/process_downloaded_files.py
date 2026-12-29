# process_download_file.py

"""
This script demonstrates how to use the NSCDataProcessor class from the nsc_student_tracker package
to process an NSC data file and produce a cleaned output.

Functionality:
- Takes a CSV file containing NSC student data as input.
- Processes the data using various cleaning and transformation methods provided by the NSCDataProcessor class.
- Outputs the cleaned and processed data in the specified format (CSV or Excel) in a specified directory.

Usage:
1. Specify the input file name, and optionally the downloads and cleaned_files directories, and the output format.
2. Run the script, and it will process the input file and save the cleaned data to the cleaned_files directory.

Example:
python process_download_file.py --file-name sample.csv --output-format excel --downloads-dir ./downloads --cleaned-files-dir ./cleaned_files
"""

import os
import argparse
from dotenv import load_dotenv
from nsc_student_tracker import NSCDataProcessor

load_dotenv()

def main(input_file, downloads_dir, cleaned_files_dir, output_format):
    # Construct full paths
    input_filepath = os.path.join(downloads_dir, input_file)
    if not os.path.exists(input_filepath):
        raise FileNotFoundError(f"The file '{input_filepath}' does not exist.")

    # Ensure the cleaned_files directory exists
    os.makedirs(cleaned_files_dir, exist_ok=True)

    # Initialize the processor
    processor = NSCDataProcessor()

    # Process the data and create the cleaned files
    print(f"Processing file: {input_filepath}")
    processor.process_nsc_data(input_filepath, cleaned_files_dir, output_format=output_format)
    print(f"Cleaned files saved in: {cleaned_files_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process and clean an NSC data file.")
    parser.add_argument(
        "--file-name",
        type=str,
        required=True,
        help="The name of the file in the downloads directory to be processed."
    )
    parser.add_argument(
        "--downloads-dir",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_REPORT_DIR") or "./downloads"),
        help="The directory containing the input file. Defaults to $NSC_REPORT_DIR, or './downloads'."
    )
    parser.add_argument(
        "--cleaned-files-dir",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_CLEANED_DIR") or "./cleaned_files"),
        help="The directory where the cleaned files will be saved. Defaults to $NSC_CLEANED_DIR, or './cleaned_files'."
    )
    parser.add_argument(
        "--output-format",
        type=str,
        choices=["csv", "excel"],
        default="csv",
        help="The format for saving the output files (csv or excel). Default is 'csv'."
    )
    args = parser.parse_args()

    main(args.file_name, args.downloads_dir, args.cleaned_files_dir, args.output_format)