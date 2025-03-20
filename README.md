# NSC Student Tracker

**NSC Student Tracker** is a Python package designed for processing data from the **National Student Clearinghouse (NSC)** Student Tracker reports. It includes tools for:
- Querying an Oracle database.
- Cleaning and processing the returned data.
- Saving and validating files in NSC-required formats.
- Handling secure file transfers with an SFTP server.

## Remote Installation

Follow these steps to set up your local environment using Conda and install the package remotely from GitHub.

### Option 1: Using the YAML file

Create a file named `nsc_student_tracker.yaml` with the following content:

```yaml
name: nsc_student_tracker
channels:
  - conda-forge
  - defaults
dependencies:
  - python=3.10
  - pip
  - pip:
    - git+https://github.com/GSU-Analytics/nsc_student_tracker.git@dev-0-1-5
```

Then run these commands:

1. Create the Conda environment from the YAML file:
   ```bash
   conda env create -f nsc_student_tracker.yaml
   ```

2. Activate the environment:
   ```bash
   conda activate nsc_student_tracker
   ```

3. Ensure pip is up-to-date:
   ```bash
   pip install --upgrade pip
   ```

4. Verify the installation:
   ```bash
   python -c "import nsc_student_tracker; print('Package installed successfully')"
   ```

### Option 2: Manual Installation

1. Create a new Conda environment with Python 3.10:
   ```bash
   conda create -n nsc_student_tracker python=3.10
   ```

2. Activate the environment:
   ```bash
   conda activate nsc_student_tracker
   ```

3. Ensure pip is up-to-date:
   ```bash
   pip install --upgrade pip
   ```

### Option 3. Install the Package from GitHub

Now that you have set up your local environment, you can install the `nsc_student_tracker` package from the GitHub repository using `pip`.

1. **Install the package**:
   
   Run the following command to install the package directly from GitHub:

   ```bash
   pip install git+https://github.com/GSU-Analytics/nsc_student_tracker.git
   ```

   This command installs the latest version of the `nsc_student_tracker` package from the remote GitHub repository.

2. **Verify the Installation**:

   To verify that the package has been installed successfully, run:

   ```bash
   pip list
   ```

   You should see `nsc_student_tracker` in the list of installed packages.

3. **Update the Package**:

   To update the package to the latest version from the GitHub repository, run:
   
   ```bash
   pip install --upgrade git+https://github.com/GSU-Analytics/nsc_student_tracker.git
   ```

## Local Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/GSU-Analytics/nsc_student_tracker.git
   cd nsc_student_tracker
   ```

2. Install the required dependencies using `pip`:
   ```bash
   pip install .
   ```

3. Alternatively, if using Conda, create a new environment:
   ```bash
   conda env create -f ncs_student_tracker.yaml
   conda activate ncs_student_tracker
   ```

## Copying Example Files

If you have installed the package via git, entering `nsc_copy_examples` via the command line, can be used to copy example files and folders to a specified directory. This is useful for setting up a working environment and seeing sample code.

To use `nsc_copy_examples`, run the following command in your terminal or command prompt within the activated Conda environment:

```cmd
nsc_copy_examples
```

The following files and folders will be copied to the destination:

- **`sample_queries`**: Contains example SQL queries for testing the database connection.
- **`cleaned_files/`**: Contains cleaned Excel output files.
- **`downloads/`**: Contains sample input CSV files for testing purposes.
- **`uploads/`**: Contains sample text files for testing the validation process.
- **`keys/`**: Placeholder folder for your RSA key for SFTP operations.
- **`config_example.py`**: Example configuration file to be updated with your settings.
- **`download_remote_file.py`**: Script to download files from the remote SFTP server.
- **`upload_pipeline.py`**: Script to run the upload process.
- **`process_downloaded_files.py`**: Script to process downloaded files.
- **`validate_upload_file.py`**: Script to validate upload files before transferring to the SFTP server.
- **`download_pipeline.py`**: Script that combines downloading and processing in one operation for a streamlined workflow.

## Configuration

Before running any scripts, you need to configure the package with your specific settings:

1. **Place Your RSA Key**:  
   You need to place your private RSA key file for SFTP operations in the `keys/` directory.
   - The `keys/` directory contains a placeholder file (`.gitkeep`) but is otherwise empty.
   - Place your private key (e.g., `001574st_nsc_rsa`) in this folder.
   
2. **Configure Database and SFTP Settings**:  
   Update the configuration file `config_example.py` with your own credentials:
   - Oracle Database connection settings.
   
   After updating, **rename the file to** `config.py`:
   ```bash
   mv config_example.py config.py
   ```

   Your `config.py` file should look something like this:
   ```python
   user = "your_db_user"
   dsn = "your_db_dsn"
   lib_dir = "/path/to/your/oracle/libs"
   ```

## Usage

### Example Scripts

There are a few example scripts in the `examples/` folder that demonstrate how to use different features of the package:

1. **`process_download_file.py`**  
   Demonstrates how to process and clean an NSC data file and save the output as a cleaned Excel file.
   
2. **`validate_upload_file.py`**  
   Shows how to validate a file in the `uploads` directory to ensure it's formatted correctly before uploading.

3. **`download_remote_file.py`**  
   Shows how to download a file from a remote SFTP server.

4. **`end_to_end_process.py`**  
   A complete end-to-end process that runs an SQL query, cleans the data, saves it as a text file, validates the file, and uploads it to the SFTP server.

5. **`download_pipeline.py`**  
   Combines the functionality of downloading and processing in a single operation. This script:
   - Connects to the NSC SFTP server
   - Downloads a specified file
   - Automatically processes the file using NSCDataProcessor
   - Outputs cleaned data in Excel or CSV format
   - Provides a streamlined workflow for regular data processing

### Using the Download Pipeline

To use the combined download pipeline, run:

```bash
python download_pipeline.py --file-name remote_sample.csv
```

This will download the file from the SFTP server and process it in one operation. Additional options include:

```bash
python download_pipeline.py --file-name remote_sample.csv --output-format csv --cleaned-files-dir ./my_cleaned_files
```

Run `python download_pipeline.py --help` for all available options.

### Sample Data

There are sample data files provided in the following directories for testing purposes:

- **`cleaned_files/`**: Contains the cleaned Excel output (`download_sample_clean.xlsx`).
- **`downloads/`**: Contains a sample input CSV file (`download_sample.csv`) which you can use to test the package's functionality.
- **`uploads/`**: Contains sample text files (`upload_sample_invalid.txt`, `upload_sample_valid.txt`) for testing the validation process.

### Running a Demo Script

To run one of the example scripts, navigate to the `examples/` directory and run the desired script. For example:

```bash
cd examples
python end_to_end_process.py
```

Make sure the `config.py` file is properly set up, and the private RSA key is placed in the `keys/` directory before running the scripts.

## Testing

To run tests, use `pytest`. Make sure you have the test data files in the `test_data/` folder and run:

```bash
pytest
```

The `test_data/` folder contains valid and invalid sample files that are used during testing.