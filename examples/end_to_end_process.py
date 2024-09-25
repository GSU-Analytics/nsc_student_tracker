# end_to_end_process.py

"""
This script demonstrates an end-to-end process using the nsc_student_tracker package:
- Executes an SQL query to retrieve data.
- Cleans the resulting DataFrame.
- Saves the cleaned data to a .txt file.
- Validates the saved file for formatting and content.
- Uploads the validated file to a remote SFTP server.

Functionality:
1. Connect to an Oracle database and execute an SQL query.
2. Clean the data using the DataCleaner class.
3. Save the cleaned data to a tab-separated .txt file.
4. Validate the file using the Validator class.
5. Upload the file to a remote SFTP server using FileManager.

Usage:
Ensure you have the correct configurations for the Oracle database and SFTP server before running the script.

"""

import os
from datetime import datetime, timedelta
from lightoracle import LightOracleConnection
from nsc_student_tracker import DataCleaner, FileManager, NSCQueryGenerator, Validator
import nsc_student_tracker.config as config

def main():
    # Upload file details
    term = ['201908', '202008', '202108', '202208', '202308']
    report_type = 'PA'
    ftp_account = "001574ST"
    submission_id = "FALL20192023_APPS"
    search_option = 'PA'
    local_upload_dir = "./uploads"
    today_date = datetime.today().strftime('%Y%m%d')
    search_begin_date = (datetime.today() - timedelta(days=60)).strftime('%Y%m%d')
    remote_upload_dir = '/Home/001574st/'

    # SFTP connection details
    hostname = 'ftps.nslc.org'
    port = 22
    username = '001574st'
    private_key_path = "./keys/001574st_nsc_rsa"
    
    # # Initialize components
    file_manager = FileManager()
    output_filename = file_manager.generate_file_name(ftp_account, submission_id, search_option)
    local_filepath = os.path.join(local_upload_dir, output_filename)

    # 1. SQL Query Generation
    query_generator = NSCQueryGenerator(term, today_date, report_type, search_begin_date)
    query = query_generator.generate_query()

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

    # 6. Upload the file to the SFTP server
    file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # Check if SFTP connection was established
    if not file_manager.sftp:
        print("Failed to establish an SFTP connection.")
        return

    try:
        # Upload the file
        remote_filepath = os.path.join(remote_upload_dir, output_filename)
        file_manager.upload_file(local_filepath, remote_filepath)
        print(f"Uploaded file '{local_filepath}' to '{remote_filepath}' successfully.")
    except Exception as e:
        print(f"An error occurred during file upload: {str(e)}")
    finally:
        # Close the SFTP connection
        file_manager.close_sftp_connection()

if __name__ == "__main__":
    main()
