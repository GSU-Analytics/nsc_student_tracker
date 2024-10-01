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
        package_dir / 'sample_scripts',
        package_dir / 'sample_queries',
        package_dir / 'cleaned_files',
        package_dir / 'downloads',
        package_dir / 'uploads',
        package_dir / 'keys'
    ]
    
    # Path to the config_example.py file inside nsc_student_tracker
    config_file = package_dir / 'config_example.py'

    # Path to the ncs_student_tracker.yaml file inside nsc_student_tracker
    yaml_file = package_dir / 'ncs_student_tracker.yaml'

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

if __name__ == "__main__":
    copy_examples_to()
