# upload_pipeline.py

"""
This script demonstrates an end-to-end process using the `nsc_student_tracker` package:
- Executes an SQL query defined in a user-provided SQL file.
- Validates the base query result to ensure it returns a list of valid seven-digit PIDM values.
- Generates a general SQL query based on the validated base query.
- Cleans the resulting DataFrame.
- Saves the cleaned data to a tab-separated .txt file.
- Validates the saved file for formatting and content.
- Uploads the validated file to a remote SFTP server.

Functionality:
1. Reads an SQL query from a file.
2. Connects to an Oracle database and executes the base SQL query.
3. Validates the base query result to ensure it contains only seven-digit PIDM values.
4. Generates a general SQL query using the `NSCQueryGenerator` class.
5. Executes the generated query to retrieve data.
6. Cleans the data using the `DataCleaner` class.
7. Saves the cleaned data to a tab-separated .txt file.
8. Validates the file using the `Validator` class.
9. Uploads the file to a remote SFTP server using `FileManager`.

Usage:
Ensure you have the correct configurations for the Oracle database and SFTP server before running the script.

Examples:
    Basic usage:
        python upload_pipeline.py --sql-file us_code.sql --report-type PA

    Custom directories and SFTP details:
        python upload_pipeline.py --sql-file us_code.sql --report-type PA \
            --query-dir ./custom_queries --upload-dir ./custom_uploads \
            --remote-dir /custom/remote --hostname custom-sftp.com \
            --port 2022 --username custom_user --private-key-path /custom/keys/private_key.pem


Returns:
    None

Raises:
    ValueError: If the base query result is invalid or required arguments are missing.
    Exception: If the file fails validation or an error occurs during upload.
"""

import os
import argparse
from datetime import datetime
from lightoracle import LightOracleConnection
from nsc_student_tracker import DataCleaner, FileManager, NSCQueryGenerator, Validator
import config as config


def main(
    sql_file,
    report_type,
    query_dir,
    upload_dir,
    remote_dir,
    hostname,
    port,
    username,
    private_key_path,
):
    today_date = datetime.today().strftime('%Y%m%d')
    search_begin_date = today_date  # Adjust as needed

    # Initialize components
    file_manager = FileManager()

    # Validate SQL Query Path and Generate Output Filepath
    query_path = file_manager.validate_query_path(sql_file, query_dir)
    local_filepath = file_manager.generate_output_filepath(sql_file, username, report_type, upload_dir)

    # SQL Query Generation
    query_generator = NSCQueryGenerator(today_date, report_type, search_begin_date)
    base_query = query_generator.read_sql_query(query_path)

    # Validate the base query
    oracle_conn = LightOracleConnection(config.user, config.dsn, config.lib_dir)
    base_query_df = oracle_conn.execute_query(base_query)
    base_query_values = base_query_df.iloc[:, 0].tolist()
    query_generator.validate_base_query(base_query_values)

    # Execute the query using lightoracle and get the data
    query = query_generator.generate_general_sql_query(base_query)
    df = oracle_conn.execute_query(query)
    print(f"Query executed successfully. Retrieved {len(df)} rows.")

    # Clean the data
    data_cleaner = DataCleaner()
    df_cleaned = data_cleaner.clean_all_columns(df)
    print(f"Data cleaned. {len(df) - len(df_cleaned)} rows removed during cleaning.")

    # Save the cleaned DataFrame as a .txt file
    file_manager.save_to_tab_separated_file(df_cleaned, today_date, upload_dir, os.path.basename(local_filepath), report_type)
    print(f"Cleaned data saved to '{local_filepath}'.")

    # Validate the file
    validator = Validator()
    is_valid, errors = validator.validate_file(local_filepath)

    if is_valid:
        print(f"File '{local_filepath}' is valid.")
    else:
        error_message = f"File '{local_filepath}' is invalid.\nValidation failed with the following errors:\n" + "\n".join(errors)
        raise Exception(error_message)

    # Upload the file to the SFTP server
    file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # Check if SFTP connection was established
    if not file_manager.sftp:
        print("Failed to establish an SFTP connection.")
        return

    try:
        # Upload the file
        remote_filepath = os.path.join(remote_dir, os.path.basename(local_filepath))
        file_manager.upload_file(local_filepath, remote_filepath)
        print(f"Uploaded file '{local_filepath}' to '{remote_filepath}' successfully.")
    except Exception as e:
        print(f"An error occurred during file upload: {str(e)}")
    finally:
        # Close the SFTP connection
        file_manager.close_sftp_connection()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Upload pipeline script for NSC student tracker.")
    parser.add_argument(
        "--sql-file",
        type=str,
        required=True,
        help="The name of the SQL file located in the query folder (e.g., us_code.sql)."
    )
    parser.add_argument(
        "--report-type",
        type=str,
        choices=['CO', 'DA', 'PA', 'SE'],
        required=True,
        help="Report type: 'CO', 'DA', 'PA', or 'SE'."
    )
    parser.add_argument(
        "--query-dir",
        type=str,
        default="./query_files",
        help="The directory containing the SQL query files. Default is './query_files'."
    )
    parser.add_argument(
        "--upload-dir",
        type=str,
        default="./uploads",
        help="The directory where the cleaned files will be saved and validated before upload. Default is './uploads'."
    )
    parser.add_argument(
        "--remote-dir",
        type=str,
        default="/Home/001574st/",
        help="The remote SFTP directory where files will be uploaded. Default is '/Home/001574st/'."
    )
    parser.add_argument(
        "--hostname",
        type=str,
        default="ftps.nslc.org",
        help="The hostname of the SFTP server. Default is 'ftps.nslc.org'."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=22,
        help="The port for connecting to the SFTP server. Default is 22."
    )
    parser.add_argument(
        "--username",
        type=str,
        default="001574st",
        help="The username for SFTP authentication. Default is '001574st'."
    )
    parser.add_argument(
        "--private-key-path",
        type=str,
        default="./keys/001574st_nsc_rsa",
        help="The path to the private key for SFTP authentication. Default is './keys/001574st_nsc_rsa'."
    )
    args = parser.parse_args()

    main(
        sql_file=args.sql_file,
        report_type=args.report_type,
        query_dir=args.query_dir,
        upload_dir=args.upload_dir,
        remote_dir=args.remote_dir,
        hostname=args.hostname,
        port=args.port,
        username=args.username,
        private_key_path=args.private_key_path,
    )
