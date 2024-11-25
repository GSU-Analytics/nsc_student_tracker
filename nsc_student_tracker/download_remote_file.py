# download_remote_file.py

"""

This script demonstrates how to use the FileManager class from the nsc_student_tracker package
to download a specific file from a remote SFTP server.

Functionality:
- Connects to an SFTP server using provided credentials and private key.
- Downloads a specific file from the remote directory to a local directory.
- Closes the SFTP connection after the download is complete.

Usage:
1. Ensure you have the correct SFTP server details and the file exists in the remote directory.
2. Run the script with the --file-name argument to specify the file to download.

Example:
python download_remote_file.py --file-name remote_sample.csv
"""

import os
import argparse
from nsc_student_tracker import FileManager

def main(file_name):
    # SFTP connection details
    hostname = 'ftps.nslc.org'
    port = 22
    username = '001574st'
    private_key_path = "./keys/001574st_nsc_rsa"  # Path to the private key for SFTP authentication

    # Remote and local file paths
    remote_dir = '/Home/001574st/receive'
    local_dir = './downloads'

    # Initialize the FileManager and create the SFTP client
    file_manager = FileManager()
    file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # Check if SFTP connection was established
    if not file_manager.sftp:
        print("Failed to establish an SFTP connection.")
        return

    try:
        # Download the specified file
        print(f"Downloading file '{file_name}' from the remote directory '{remote_dir}'...")
        file_manager.download_named_files(remote_dir, local_dir, filenames=[file_name])
        print(f"File downloaded successfully to '{local_dir}'.")
    except Exception as e:
        print(f"An error occurred during file download: {str(e)}")
    finally:
        # Close the SFTP connection
        file_manager.close_sftp_connection()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download a specific file from an SFTP server.")
    parser.add_argument(
        "--file-name",
        type=str,
        required=True,
        help="The name of the file to download from the SFTP server."
    )
    args = parser.parse_args()
    main(args.file_name)