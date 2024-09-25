# process_download_file.py

"""
process_download_file.py

This script demonstrates how to use the NSCDataProcessor class from the nsc_student_tracker package
to process an NSC data file and produce a cleaned Excel output.

Functionality:
- Takes a CSV file containing NSC student data as input.
- Processes the data using various cleaning and transformation methods provided by the NSCDataProcessor class.
- Outputs the cleaned and processed data to an Excel file in a specified directory.

Usage:
1. Set the input CSV file path and the desired output Excel file path.
2. Run the script, and it will process the input file and save the cleaned data as an Excel file.

Example:
To process a file located at "./downloads/download_sample.csv" and save the cleaned result to
"./cleaned_files/download_sample_clean.xlsx", simply run the script and it will handle the file processing.

"""

import os
from nsc_student_tracker import NSCDataProcessor

def main():
    # Define input and output file paths
    input_filepath = "./downloads/download_sample.csv"
    output_filepath = "./cleaned_files/download_sample_clean.xlsx"
    
    # Initialize the processor
    processor = NSCDataProcessor()
    
    # Process the data and create the cleaned Excel file
    print(f"Processing file: {input_filepath}")
    processor.process_nsc_data(input_filepath, output_filepath)
    print(f"Output written to: {output_filepath}")

if __name__ == "__main__":
    main()
