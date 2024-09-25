# file: nsc_student_tracker/copy_examples.py
import os
import shutil
from pathlib import Path

def copy_examples_to(destination_dir=None):
    """
    Copy the examples and sample data files to a user-specified directory.
    
    Parameters:
    - destination_dir (str): Path to the directory where the files should be copied.
                             If not provided, defaults to the current working directory.
    """
    package_dir = Path(__file__).resolve().parent

    # Paths to example directories within the package
    example_dirs = [
        package_dir / 'examples',
        package_dir / 'cleaned_files',
        package_dir / 'downloads',
        package_dir / 'uploads'
    ]

    # Set destination directory
    if destination_dir is None:
        destination_dir = Path.cwd()
    else:
        destination_dir = Path(destination_dir)

    # Ensure destination directory exists
    os.makedirs(destination_dir, exist_ok=True)

    # Copy each directory of example files
    for example_dir in example_dirs:
        if example_dir.exists():
            shutil.copytree(example_dir, destination_dir / example_dir.name, dirs_exist_ok=True)
            print(f"Copied '{example_dir.name}' to '{destination_dir}'")

if __name__ == "__main__":
    copy_examples_to()
