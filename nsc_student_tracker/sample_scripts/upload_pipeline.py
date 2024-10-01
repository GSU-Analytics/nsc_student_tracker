"""
This script demonstrates an end-to-end process using the `nsc_student_tracker` package:
- Executes an SQL query to retrieve data from either a user-defined script or a file.
- Cleans the resulting DataFrame.
- Saves the cleaned data to a tab-separated .txt file.
- Validates the saved file for formatting and content.
- Uploads the validated file to a remote SFTP server.

Functionality:
1. Connects to an Oracle database and executes an SQL query.
2. Cleans the data using the `DataCleaner` class.
3. Saves the cleaned data to a tab-separated .txt file.
4. Validates the file using the `Validator` class.
5. Uploads the file to a remote SFTP server using `FileManager`.

Usage:
Ensure you have the correct configurations for the Oracle database and SFTP server before running the script.

Args:
    query_type (str): Type of query to execute. Options are 'from_script' or 'from_file'.
    term_values (list[str], optional): List of term values. Required if `query_type` is 'from_script'.
    report_type (str, optional): Report type, either 'PA' or 'SE'. Required if `query_type` is 'from_script'.
    submission_id (str, optional): Submission ID. Required if `query_type` is 'from_script'.
    query_file_path (str, optional): Path to the SQL query file. Required if `query_type` is 'from_file'.

Examples:
    Running the script using a generated query from script parameters:

        $ python upload_pipeline.py from_script --term_values 201908 202008 202108 --report_type PA --submission_id FALL20192023_APPS

    Running the script using a query from an SQL file:

        $ python upload_pipeline.py from_file --query_file_path ./queries/query_file.sql --report_type PA

Returns:
    None

Raises:
    ValueError: If required arguments are missing based on the `query_type`.
    Exception: If the file fails validation or an error occurs during upload.

Requirements:
    - Python 3.6 or later.
    - `lightoracle` and `nsc_student_tracker` packages installed.
    - Proper configurations for connecting to the Oracle database.
    - Valid SFTP credentials and key for uploading files.

"""

import os
import argparse
from datetime import datetime, timedelta
from lightoracle import LightOracleConnection
from nsc_student_tracker import DataCleaner, FileManager, NSCQueryGenerator, Validator
import config as config

def main(query_type, term_values=None, report_type=None, submission_id=None, query_file_path=None):
    # Upload file details
    ftp_account = "001574ST"
    local_upload_dir = "./uploads"
    today_date = datetime.today().strftime('%Y%m%d')
    search_begin_date = (datetime.today() - timedelta(days=60)).strftime('%Y%m%d')
    remote_upload_dir = '/Home/001574st/'

    # SFTP connection details
    hostname = 'ftps.nslc.org'
    port = 22
    username = '001574st'
    private_key_path = "./keys/001574st_nsc_rsa"

    # Initialize components
    file_manager = FileManager()

    # 1. SQL Query Generation
    if query_type == 'from_script':
        if not term_values or not report_type or not submission_id:
            raise ValueError("For 'from_script' query type, 'term_values', 'report_type', and 'submission_id' must be provided.")
        
        output_filename = file_manager.generate_file_name(ftp_account, submission_id, report_type)
        query_generator = NSCQueryGenerator(term_values, today_date, report_type, search_begin_date)
        query = query_generator.generate_query()

    elif query_type == 'from_file':
        if not query_file_path:
            raise ValueError("For 'from_file' query type, 'query_file_path' must be provided.")
        
        # Read the SQL query from the file and remove the ";" if present
        with open(query_file_path, 'r') as file:
            query = file.read().replace(';', '')
        
        output_filename = os.path.splitext(os.path.basename(query_file_path))[0] + ".txt"
    else:
        raise ValueError("Invalid 'query_type' provided. Must be 'from_script' or 'from_file'.")

    local_filepath = os.path.join(local_upload_dir, output_filename)

    # 2. Execute the query using lightoracle and get the data
    oracle_conn = LightOracleConnection(config.user, config.dsn, config.lib_dir)
    df = oracle_conn.execute_query(query)
    print(f"Query executed successfully. Retrieved {len(df)} rows.")

    # 3. Clean the data
    data_cleaner = DataCleaner()
    df_cleaned = data_cleaner.clean_all_columns(df)
    print(f"Data cleaned. {len(df) - len(df_cleaned)} rows removed during cleaning.")

    # 4. Save the cleaned DataFrame as a .txt file
    file_manager.save_to_tab_separated_file(df_cleaned, today_date, local_upload_dir, output_filename, report_type)
    print(f"Cleaned data saved to '{local_filepath}'.")

    # 5. Validate the file
    validator = Validator()
    is_valid, errors = validator.validate_file(local_filepath)

    if is_valid:
        print(f"File '{local_filepath}' is valid.")
    else:
        error_message = f"File '{local_filepath}' is invalid.\nValidation failed with the following errors:\n" + "\n".join(errors)
        raise Exception(error_message)

    # # 6. Upload the file to the SFTP server
    # file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # # Check if SFTP connection was established
    # if not file_manager.sftp:
    #     print("Failed to establish an SFTP connection.")
    #     return

    # try:
    #     # Upload the file
    #     remote_filepath = os.path.join(remote_upload_dir, output_filename)
    #     file_manager.upload_file(local_filepath, remote_filepath)
    #     print(f"Uploaded file '{local_filepath}' to '{remote_filepath}' successfully.")
    # except Exception as e:
    #     print(f"An error occurred during file upload: {str(e)}")
    # finally:
    #     # Close the SFTP connection
    #     file_manager.close_sftp_connection()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Upload pipeline script for NSC student tracker.")
    parser.add_argument('query_type', choices=['from_script', 'from_file'], help="Specify whether to use 'from_script' or 'from_file' for the query.")
    parser.add_argument('--term_values', nargs='+', help="List of term values. Required if query_type is 'from_script'.")
    parser.add_argument('--report_type', choices=['CO', 'DA', 'PA', 'SE'], help="Report type: 'CO', 'DA', 'PA', or 'SE'.")
    parser.add_argument('--submission_id', help="Submission ID. Required if query_type is 'from_script'.")
    parser.add_argument('--query_file_path', help="Path to the SQL query file. Required if query_type is 'from_file'.")

    args = parser.parse_args()

    main(
        query_type=args.query_type,
        term_values=args.term_values,
        report_type=args.report_type,
        submission_id=args.submission_id,
        query_file_path=args.query_file_path
    )
