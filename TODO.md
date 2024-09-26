Move the folders (`examples`, `cleaned_files`, `downloads`, etc.) inside the `nsc_student_tracker` directory. Here's how you can restructure your project:

1. **Move the relevant directories inside `nsc_student_tracker`**:
   - Move the `examples`, `cleaned_files`, `downloads`, and `uploads` directories inside the `nsc_student_tracker` package.

2. **Update `MANIFEST.in` and `setup.py`**:
   - Ensure your `MANIFEST.in` and `setup.py` files include these directories correctly.

### Example project structure after moving the directories:

```
nsc_student_tracker/
│
├── nsc_student_tracker/
│   ├── __init__.py
│   ├── copy_examples.py
│   ├── examples/
│   │   ├── download_remote_file.py
│   │   ├── ...
│   ├── cleaned_files/
│   │   ├── download_sample_clean.xlsx
│   ├── downloads/
│   │   ├── download_sample.csv
│   ├── uploads/
│   │   ├── upload_sample_valid.txt
│   │   ├── upload_sample_invalid.txt
│   ├── data_cleaner/
│   ├── file_manager/
│   ├── mappings/
│   ├── processor/
│   ├── query/
│   ├── validator/
├── MANIFEST.in
├── setup.py
├── README.md
└── config_example.py
```

### Update `MANIFEST.in`:
```plaintext
# Include all Python source files and non-Python files for the package
recursive-include nsc_student_tracker *

# Include the examples, cleaned_files, downloads, uploads directories
recursive-include nsc_student_tracker/examples *
recursive-include nsc_student_tracker/cleaned_files *
recursive-include nsc_student_tracker/downloads *
recursive-include nsc_student_tracker/uploads *

# Include specific config example file and YAML configuration
include config_example.py
include ncs_student_tracker.yaml

# Include README and any documentation files
include README.md
```

### Update `copy_examples.py`:
```python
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
    # The package directory, now within nsc_student_tracker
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
    print(f"Destination directory: {destination_dir}")

    # Copy each directory of example files
    for example_dir in example_dirs:
        if example_dir.exists():
            shutil.copytree(example_dir, destination_dir / example_dir.name, dirs_exist_ok=True)
            print(f"Copied '{example_dir.name}' to '{destination_dir}'")
        else:
            print(f"Directory '{example_dir}' not found!")
```

### Update `setup.py`:
Make sure the `package_data` section is updated correctly to include the files inside `nsc_student_tracker`.

```python
package_data={
    'nsc_student_tracker': [
        'examples/*.py',
        'cleaned_files/*.xlsx',
        'downloads/*.csv',
        'uploads/*.txt',
    ],
},
```

### Why this works:
By moving the directories inside `nsc_student_tracker`, they will now be part of the Python package and will be correctly installed when you use `pip`. This way, you can reference these directories within the package, and they will be accessible when running the package scripts (such as `copy_examples.py`).