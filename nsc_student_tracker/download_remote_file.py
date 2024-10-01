"""
download_remote_file.py

This script demonstrates how to use the FileManager class from the nsc_student_tracker package
to download a specific file from a remote SFTP server.

Functionality:
- Connects to an SFTP server using provided credentials and private key.
- Downloads a specific file from the remote directory to a local directory.
- Closes the SFTP connection after the download is complete.

Usage:
1. Ensure you have the correct SFTP server details and the file exists in the remote directory.
2. Run the script, and it will download the file to the specified local directory.

Example:
To download a file named 'remote_sample.csv' from the SFTP server, specify the correct remote and local paths,
and run the script.

"""

import os
from nsc_student_tracker import FileManager

def main():
    # SFTP connection details
    hostname = 'ftps.nslc.org'
    port = 22
    username = '001574st'
    private_key_path = "./keys/001574st_nsc_rsa"  # Path to the private key for SFTP authentication

    # Remote and local file paths
    remote_dir = '/Home/001574st/receive'
    local_dir = './downloads'
    specific_file = 'remote_sample.csv'  # Replace with the actual file name you want to download

    # Initialize the FileManager and create the SFTP client
    file_manager = FileManager()
    file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # Check if SFTP connection was established
    if not file_manager.sftp:
        print("Failed to establish an SFTP connection.")
        return

    try:
        # Download the specific file
        print(f"Downloading file '{specific_file}' from the remote directory '{remote_dir}'...")
        file_manager.download_named_files(remote_dir, local_dir, filenames=[specific_file])
        print(f"File downloaded successfully to '{local_dir}'.")
    except Exception as e:
        print(f"An error occurred during file download: {str(e)}")
    finally:
        # Close the SFTP connection
        file_manager.close_sftp_connection()

if __name__ == "__main__":
    main()
