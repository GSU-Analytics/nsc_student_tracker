# download_pipeline.py

"""
This script combines the functionality of download_remote_file.py and process_downloaded_files.py
to create a complete download pipeline for NSC StudentTracker data.

Functionality:
- Connects to an SFTP server using provided credentials and private key.
- Downloads a specified file from the remote directory to a local directory.
- Processes the downloaded data using the NSCDataProcessor class.
- Outputs the cleaned and processed data in the specified format (CSV or Excel).

Usage:
1. Ensure you have the correct SFTP server details and the file exists in the remote directory.
2. Run the script with the required arguments.

Example:
python download_pipeline.py --file-name remote_sample.csv --output-format excel
"""

import os
import argparse
from dotenv import load_dotenv
from nsc_student_tracker import FileManager, NSCDataProcessor

load_dotenv()

def main(
    file_name,
    hostname,
    port,
    username,
    private_key_path,
    remote_dir,
    local_downloads_dir="./downloads",
    cleaned_files_dir="./cleaned_files",
    output_format="excel"
):
    """
    Execute the complete download and processing pipeline.
    
    Args:
        file_name (str): The name of the file to download from the SFTP server.
        hostname (str): The SFTP server hostname. Set via $NSC_SFTP_HOST or --hostname.
        port (int): The SFTP server port. Set via $NSC_SFTP_PORT or --port.
        username (str): The SFTP username. Set via $NSC_SFTP_USERNAME or --username.
        private_key_path (str): Path to the private key file. Set via $NSC_SFTP_PRIVATE_KEY_PATH or --private-key-path.
        remote_dir (str): The remote directory path. Set via $NSC_SFTP_DOWNLOAD_DIR or --remote-dir.
        local_downloads_dir (str, optional): The local directory to download files to. Default is './downloads'.
        cleaned_files_dir (str, optional): The directory to save processed files. Default is './cleaned_files'.
        output_format (str, optional): Format for saving processed files ('csv' or 'excel'). Default is 'excel'.
    """
    # Ensure the directories exist
    os.makedirs(local_downloads_dir, exist_ok=True)
    os.makedirs(cleaned_files_dir, exist_ok=True)
    
    print(f"Starting download pipeline for file: {file_name}")
    
    # Step 1: Initialize the FileManager and create the SFTP client
    file_manager = FileManager()
    print(f"Connecting to SFTP server {hostname}:{port} as {username}...")
    file_manager.create_sftp_client(hostname, port, username, private_key_path)

    # Check if SFTP connection was established
    if not file_manager.sftp:
        print("Failed to establish an SFTP connection. Aborting pipeline.")
        return

    try:
        # Step 2: Download the specified file
        print(f"Downloading file '{file_name}' from '{remote_dir}'...")
        file_manager.download_named_files(remote_dir, local_downloads_dir, filenames=[file_name])
        
        # Construct the local file path
        local_filepath = os.path.join(local_downloads_dir, file_name)
        
        # Verify that the file was downloaded successfully
        if not os.path.exists(local_filepath):
            print(f"Error: File '{file_name}' was not downloaded successfully.")
            return
        
        print(f"File downloaded successfully to '{local_filepath}'.")
        
        # Step 3: Close the SFTP connection as it's no longer needed
        file_manager.close_sftp_connection()
        
        # Step 4: Process the downloaded file
        print(f"Processing downloaded file: {local_filepath}")
        processor = NSCDataProcessor()
        processor.process_nsc_data(local_filepath, cleaned_files_dir, output_format=output_format)
        
        print(f"Processing complete. Cleaned files saved in: {cleaned_files_dir}")
        print("Download and processing pipeline completed successfully!")
        
    except Exception as e:
        print(f"An error occurred during the pipeline: {str(e)}")
    finally:
        # Ensure the SFTP connection is closed
        if hasattr(file_manager, 'sftp') and file_manager.sftp:
            file_manager.close_sftp_connection()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download and process an NSC data file.")
    parser.add_argument(
        "--file-name",
        type=str,
        required=True,
        help="The name of the file to download from the SFTP server."
    )
    parser.add_argument(
        "--hostname",
        type=str,
        default=os.environ.get("NSC_SFTP_HOST", "ftps.nslc.org"),
        help="The hostname of the SFTP server. Defaults to $NSC_SFTP_HOST, or 'ftps.nslc.org'."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("NSC_SFTP_PORT", 22)),
        help="The port for connecting to the SFTP server. Defaults to $NSC_SFTP_PORT, or 22."
    )
    parser.add_argument(
        "--username",
        type=str,
        default=os.environ.get("NSC_SFTP_USERNAME"),
        help="The username for SFTP authentication. Defaults to $NSC_SFTP_USERNAME."
    )
    parser.add_argument(
        "--private-key-path",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_SFTP_PRIVATE_KEY_PATH") or ""),
        help="The path to the private key for SFTP authentication. Defaults to $NSC_SFTP_PRIVATE_KEY_PATH."
    )
    parser.add_argument(
        "--remote-dir",
        type=str,
        default=os.environ.get("NSC_SFTP_DOWNLOAD_DIR"),
        help="The remote directory path. Defaults to $NSC_SFTP_DOWNLOAD_DIR."
    )
    parser.add_argument(
        "--local-downloads-dir",
        type=str,
        default=os.path.expanduser(os.environ.get("NSC_REPORT_DIR") or "./downloads"),
        help="The local directory to download files to. Defaults to $NSC_REPORT_DIR, or './downloads'."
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
        default="excel",
        help="The format for saving the output files (csv or excel). Default is 'excel'."
    )
    args = parser.parse_args()

    missing = [name for name, val in [
        ("--username/NSC_SFTP_USERNAME", args.username),
        ("--private-key-path/NSC_SFTP_PRIVATE_KEY_PATH", args.private_key_path),
        ("--remote-dir/NSC_SFTP_DOWNLOAD_DIR", args.remote_dir),
    ] if not val]
    if missing:
        parser.error(f"Missing required settings (set via .env or CLI flag): {', '.join(missing)}")

    main(
        file_name=args.file_name,
        hostname=args.hostname,
        port=args.port,
        username=args.username,
        private_key_path=args.private_key_path,
        remote_dir=args.remote_dir,
        local_downloads_dir=args.local_downloads_dir,
        cleaned_files_dir=args.cleaned_files_dir,
        output_format=args.output_format
    )