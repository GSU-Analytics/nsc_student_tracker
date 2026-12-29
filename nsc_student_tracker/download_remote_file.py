# download_remote_file.py

"""

This script demonstrates how to use the FileManager class from the nsc_student_tracker package
to download a specific file from a remote SFTP server.

Functionality:
- Connects to an SFTP server using provided credentials and private key.
- Downloads a specific file from the remote directory to a local directory.
- Closes the SFTP connection after the download is complete.

Usage:
1. Ensure you have a `.env` file (see `.env.example`) in this directory with your SFTP server details.
2. Run the script with the --file-name argument to specify the file to download.

Example:
python download_remote_file.py --file-name remote_sample.csv
"""

import os
import sys
import argparse
from dotenv import load_dotenv
from nsc_student_tracker import FileManager

load_dotenv()

def main(file_name, local_dir='./downloads'):
    # SFTP connection details
    hostname = os.environ.get("NSC_SFTP_HOST", "ftps.nslc.org")
    port = int(os.environ.get("NSC_SFTP_PORT", 22))
    username = os.environ.get("NSC_SFTP_USERNAME")
    private_key_path = os.path.expanduser(os.environ.get("NSC_SFTP_PRIVATE_KEY_PATH") or "")
    remote_dir = os.environ.get("NSC_SFTP_DOWNLOAD_DIR")

    missing = [name for name, val in [
        ("NSC_SFTP_USERNAME", username),
        ("NSC_SFTP_PRIVATE_KEY_PATH", private_key_path),
        ("NSC_SFTP_DOWNLOAD_DIR", remote_dir),
    ] if not val]
    if missing:
        sys.exit(f"Missing required .env settings: {', '.join(missing)}")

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
    parser.add_argument(
        "--local-downloads-dir",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_REPORT_DIR") or "./downloads"),
        help="The local directory to download files to. Defaults to $NSC_REPORT_DIR, or './downloads'."
    )
    args = parser.parse_args()
    main(args.file_name, args.local_downloads_dir)
