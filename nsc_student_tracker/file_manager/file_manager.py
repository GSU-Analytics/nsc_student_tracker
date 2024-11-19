# file_manager/file_manager.py

import os
import paramiko
import pandas as pd
from datetime import datetime

class FileManager:
    """
    Handles file naming conventions, saving data to files, and SFTP operations for NSC StudentTracker requests.
    """

    def __init__(self):
        """
        Initializes the FileManager.
        """

    def validate_query_path(self, sql_file, query_dir):
        """
        Validates the existence of the SQL file in the specified directory.

        Parameters:
        - sql_file: str, the name of the SQL file.
        - query_dir: str, the directory where SQL files are located.

        Returns:
        - str: Full path to the SQL file if it exists.

        Raises:
        - FileNotFoundError: If the SQL file does not exist.
        """
        query_path = os.path.join(query_dir, sql_file)
        if not os.path.exists(query_path):
            raise FileNotFoundError(f"The specified SQL file '{sql_file}' does not exist in the {query_dir} directory.")
        return query_path

    def generate_output_filepath(self, sql_file, ftp_account, report_type, upload_dir):
        """
        Generates the output file path based on the SQL file name, FTP account, and report type.

        Parameters:
        - sql_file: str, the name of the SQL file.
        - ftp_account: str, the FTP account identifier.
        - report_type: str, the report type.
        - upload_dir: str, the directory where the file should be saved.

        Returns:
        - str: Full path to the output file.
        """
        query_file_name = os.path.splitext(sql_file)[0]  # Remove extension
        output_file_base_name = self.generate_file_name(ftp_account, query_file_name, report_type)

        # Ensure filename ends with ".txt"
        if not output_file_base_name.endswith(".txt"):
            output_file_base_name += ".txt"

        return os.path.join(upload_dir, output_file_base_name)

    def generate_file_name(self, ftp_account, query_file_name, search_option):
        """
        Generates a file name following the StudentTracker naming conventions.

        Returns:
        - str: A formatted file name.
        """
        # Get the current date and time in the format MMDDYYYYHHMMSS
        date_time_str = datetime.now().strftime('%m%d%Y%H%M%S')

        # Format the file name using the provided parameters
        file_name = f"{ftp_account}_{query_file_name}_{search_option}_{date_time_str}.txt"

        return file_name

    def save_to_tab_separated_file(self, df, today_date, folder_path, filename, report_type):
        """
        Saves the DataFrame to a tab-separated text file with a footer containing the total row count.
        Removes headers after the 'I' column but keeps the column data.

        Parameters:
        - df: pandas.DataFrame, the DataFrame to save.
        - today_date: str, the current date in 'YYYYMMDD' format.
        - folder_path: str, the folder where the file should be saved.
        - filename: str, the name of the file to save.
        - report_type: str, the report type, either 'SE' or 'PA'.
        """
        # Ensure the folder path exists
        os.makedirs(folder_path, exist_ok=True)

        # Full path to save the file
        full_path = os.path.join(folder_path, filename)

        # Define the headers that should remain, making sure each value is a string
        initial_headers = [
            'H1', '001574', '00', 'Georgia State University', 
            today_date, report_type, 'I'
        ]

        # Ensure no None values exist in the headers
        headers = [str(header) if header is not None else '' for header in initial_headers]
        
        # Create a list of headers: keep the initial headers and replace others with empty strings
        headers += [''] * (df.shape[1] - len(headers))

        # Save the DataFrame with the headers manipulated as needed
        with open(full_path, 'w', newline='', encoding='utf-8') as f:
            # Write the modified header row
            f.write('\t'.join(headers) + '\n')
            
            # Write the data rows without headers
            df.to_csv(f, sep='\t', index=False, header=False, chunksize=1000)

            # Append the footer line with the total row count (including header and T1 row)
            total_rows = len(df) + 2  # Including header row and T1 row
            f.write(f"T1\t{total_rows}\n")

    # SFTP Methods
    def create_sftp_client(self, hostname, port, username, private_key_path):
        """
        Establishes an SFTP connection using paramiko.

        Parameters:
        - hostname: str, the SFTP server hostname.
        - port: int, the SFTP port number.
        - username: str, the SFTP username.
        - private_key_path: str, path to the private key file.

        Returns:
        - None
        """
        try:
            private_key = paramiko.RSAKey.from_private_key_file(private_key_path)
            self.transport = paramiko.Transport((hostname, port))
            self.transport.connect(username=username, pkey=private_key)
            self.sftp = paramiko.SFTPClient.from_transport(self.transport)
            print("SFTP connection established.")
        except Exception as e:
            print(f"Failed to connect: {str(e)}")
            self.sftp = None

    def close_sftp_connection(self):
        """
        Closes the SFTP connection and the associated transport.
        """
        if self.sftp:
            self.sftp.close()
            self.transport.close()
            print("SFTP connection closed.")

    def upload_file(self, local_path, remote_path):
        """
        Uploads a local file to a remote SFTP server.

        Parameters:
        - local_path: str, the path to the local file.
        - remote_path: str, the path to the remote file on the SFTP server.

        Returns:
        - None
        """
        try:
            self.sftp.put(local_path, remote_path)
            print(f"File {local_path} successfully uploaded to {remote_path}")
        except Exception as e:
            print(f"An error occurred while uploading the file: {str(e)}")

    def list_files(self, remote_dir):
        """
        Retrieves a list of files from a remote directory.

        Parameters:
        - remote_dir: str, the remote directory path.

        Returns:
        - list: A list of file names in the remote directory.
        """
        try:
            return self.sftp.listdir(remote_dir)
        except Exception as e:
            print(f"An error occurred while retrieving file list: {str(e)}")
            return []

    def download_named_files(self, remote_dir, local_dir, filenames):
        """
        Downloads specific files from a remote directory by name.

        Parameters:
        - remote_dir: str, the remote directory path.
        - local_dir: str, the local directory path.
        - filenames: list, the list of filenames to download.

        Returns:
        - None
        """
        try:
            file_list = self.sftp.listdir_attr(remote_dir)
            matched_files = [f for f in file_list if f.filename in filenames]

            if not matched_files:
                print(f"No matching files found for {filenames}")
                return

            if not os.path.exists(local_dir):
                os.makedirs(local_dir)

            for file_attr in matched_files:
                remote_file = os.path.join(remote_dir, file_attr.filename)
                local_file = os.path.join(local_dir, file_attr.filename)
                self.sftp.get(remote_file, local_file)
                print(f"Downloaded: {file_attr.filename} to {local_file}")

        except Exception as e:
            print(f"An error occurred while downloading: {str(e)}")

    def download_newest_files(self, remote_dir, local_dir, count=1):
        """
        Downloads the most recent files from a remote directory.

        Parameters:
        - remote_dir: str, the remote directory path.
        - local_dir: str, the local directory path.
        - count: int, the number of most recent files to download.

        Returns:
        - None
        """
        try:
            file_list = self.sftp.listdir_attr(remote_dir)
            matched_files = sorted(file_list, key=lambda f: f.st_mtime, reverse=True)[:count]

            if not matched_files:
                print(f"No files found in the remote directory.")
                return
            
            if not os.path.exists(local_dir):
                os.makedirs(local_dir)

            for file_attr in matched_files:
                remote_file = os.path.join(remote_dir, file_attr.filename)
                local_file = os.path.join(local_dir, file_attr.filename)
                self.sftp.get(remote_file, local_file)
                print(f"Downloaded: {file_attr.filename} to {local_file}")

        except Exception as e:
            print(f"An error occurred while downloading: {str(e)}")

    def download_all_files(self, remote_dir, local_dir):
        """
        Downloads all files from a remote directory.

        Parameters:
        - remote_dir: str, the remote directory path.
        - local_dir: str, the local directory path.

        Returns:
        - None
        """
        try:
            file_list = self.sftp.listdir_attr(remote_dir)

            for file_attr in file_list:
                remote_file = os.path.join(remote_dir, file_attr.filename)
                local_file = os.path.join(local_dir, file_attr.filename)
                self.sftp.get(remote_file, local_file)
                print(f"Downloaded: {file_attr.filename} to {local_file}")

        except Exception as e:
            print(f"An error occurred while downloading: {str(e)}")