import os
import shutil
from pathlib import Path

def copy_examples_to(destination_dir=None):
    """
    Copy the examples, sample data files, config_example.py, and keys directory to a user-specified directory.
    
    Parameters:
    - destination_dir (str): Path to the directory where the files should be copied.
                             If not provided, defaults to the current working directory.
    """
    # The package directory
    package_dir = Path(__file__).resolve().parent

    # Paths to example directories and config_example.py within the package
    example_dirs = [
        package_dir / 'query_files',
        package_dir / 'cleaned_files',
        package_dir / 'downloads',
        package_dir / 'uploads',
        package_dir / 'keys'
    ]
    
    # Path to the config_example.py file inside nsc_student_tracker
    config_file = package_dir / 'config_example.py'

    # Path to the ncs_student_tracker.yaml file inside nsc_student_tracker
    yaml_file = package_dir / 'ncs_student_tracker.yaml'

    # Path to dowload_remote_file.py
    download_remote_file = package_dir / 'download_remote_file.py'

    # Path to upload_pipeline.py
    upload_pipeline = package_dir / 'upload_pipeline.py'

    # Path to process_downloaded_files.py
    process_downloaded_files = package_dir / 'process_downloaded_files.py'

    # Path to validate_upload_file.py
    validate_upload_file = package_dir / 'validate_upload_file.py'
    
    # Path to download_pipeline.py (new combined script)
    download_pipeline = package_dir / 'download_pipeline.py'

    # Set destination directory
    if destination_dir is None:
        destination_dir = Path.cwd()
    else:
        destination_dir = Path(destination_dir)

    # Ensure destination directory exists
    os.makedirs(destination_dir, exist_ok=True)
    print(f"Destination directory: {destination_dir}")

    # Copy each directory of example files
    for example_dir in example_dirs:
        if example_dir.exists():
            shutil.copytree(example_dir, destination_dir / example_dir.name, dirs_exist_ok=True)
            print(f"Copied '{example_dir.name}' to '{destination_dir}'")
        else:
            print(f"Directory '{example_dir}' not found!")

    # Copy config_example.py
    if config_file.exists():
        shutil.copy(config_file, destination_dir)
        print(f"Copied 'config_example.py' to '{destination_dir}'")
    else:
        print(f"'config_example.py' not found!")

    # Copy ncs_student_tracker.yaml
    if yaml_file.exists():
        shutil.copy(yaml_file, destination_dir)
        print(f"Copied 'ncs_student_tracker.yaml' to '{destination_dir}'")
    else:
        print(f"'ncs_student_tracker.yaml' not found!")

    # Copy download_remote_file.py
    if download_remote_file.exists():
        shutil.copy(download_remote_file, destination_dir)
        print(f"Copied 'download_remote_file.py' to '{destination_dir}'")
    else:
        print(f"'download_remote_file.py' not found!")

    # Copy upload_pipeline.py
    if upload_pipeline.exists():
        shutil.copy(upload_pipeline, destination_dir)
        print(f"Copied 'upload_pipeline.py' to '{destination_dir}'")
    else:
        print(f"'upload_pipeline.py' not found!")

    # Copy process_downloaded_files.py
    if process_downloaded_files.exists():
        shutil.copy(process_downloaded_files, destination_dir)
        print(f"Copied 'process_downloaded_files.py' to '{destination_dir}'")
    else:
        print(f"'process_downloaded_files.py' not found!")

    # Copy validate_upload_file.py
    if validate_upload_file.exists():
        shutil.copy(validate_upload_file, destination_dir)
        print(f"Copied 'validate_upload_file.py' to '{destination_dir}'")
    else:
        print(f"'validate_upload_file.py' not found!")
        
    if download_pipeline.exists():
        shutil.copy(download_pipeline, destination_dir)
        print(f"Copied 'download_pipeline.py' to '{destination_dir}'")
    else:
        print(f"'download_pipeline.py' not found!")

if __name__ == "__main__":
    copy_examples_to()