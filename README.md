# NSC Student Tracker

**NSC Student Tracker** is a Python package for processing data from the **National Student Clearinghouse (NSC)** Student Tracker service. It includes tools for:
- Querying an Oracle database to build a StudentTracker request file.
- Cleaning and processing NSC report data.
- Saving and validating files in NSC-required formats.
- Handling secure file transfers with NSC's SFTP server.

## Setup

This is the recommended way to get running: clone the repo, install it in editable mode, and configure it in place.

### 1. Clone the repo

```bash
git clone https://github.com/GSU-Analytics/nsc_student_tracker.git
cd nsc_student_tracker
```

### 2. Create an environment and install the package

```bash
conda create -n nsc_student_tracker python=3.10
conda activate nsc_student_tracker
pip install -e .
```

`pip install -e .` installs `nsc_student_tracker` in "editable" mode — the scripts you run are the same files you just cloned, so there's no separate copy to keep in sync.

### 3. Configure your settings

All configuration and working files live in the `nsc_student_tracker/` package directory (the one containing `upload_pipeline.py`, `keys/`, `query_files/`, etc.):

```bash
cd nsc_student_tracker
```

**a. Set up your `.env` file**

```bash
cp .env.example .env
```

Edit `.env` with your Oracle and NSC SFTP settings:

```dotenv
ORACLE_USER=your_db_user
ORACLE_DSN=host:port/service_name
ORACLE_LIB_DIR=C:\path\to\instantclient
NSC_SEARCH_BEGIN_DATE=20210801

NSC_SFTP_HOST=ftps.nslc.org
NSC_SFTP_PORT=22
NSC_SFTP_USERNAME=your_nsc_school_code
NSC_SFTP_PRIVATE_KEY_PATH=./keys/your_nsc_rsa_key
NSC_SFTP_UPLOAD_DIR=/Home/your_nsc_school_code
NSC_SFTP_DOWNLOAD_DIR=/Home/your_nsc_school_code/receive
```

`NSC_SFTP_UPLOAD_DIR` and `NSC_SFTP_DOWNLOAD_DIR` are different folders: batch query files you send to NSC go in the account root (`NSC_SFTP_UPLOAD_DIR`), while report files NSC sends back land in a `receive` subfolder (`NSC_SFTP_DOWNLOAD_DIR`).

`NSC_SEARCH_BEGIN_DATE` sets how far back NSC searches for enrollment records (format `YYYYMMDD`). It's optional — if left unset, it silently defaults to **today's date**, which means NSC will only return enrollments beginning on or after the day you ran the query. Set it explicitly (or pass `--search-begin-date` per run) to control the historical window you actually want.

`.env` is gitignored and never committed — it's the only place your credentials and school code live.

By default, the scripts read and write in the folders beside them. To keep student data outside the repo, set any of these in `.env`. Command-line options override them.

| Setting | Holds | Default |
|---|---|---|
| `NSC_QUERY_DIR` | base queries | `./query_files` |
| `NSC_REQUEST_DIR` | request files sent to NSC | `./uploads` |
| `NSC_REPORT_DIR` | reports received from NSC | `./downloads` |
| `NSC_CLEANED_DIR` | cleaned reports | `./cleaned_files` |

**b. Drop in your RSA key**

Place your NSC-issued private key in `keys/`:

```
keys/your_nsc_rsa_key
```

Make sure `NSC_SFTP_PRIVATE_KEY_PATH` in `.env` points to it.

**c. Drop in your base query**

The base query returns the population of students (as PIDM values) to include in your StudentTracker request. Add your SQL file to `query_files/` — see `query_files/sample_base_query.sql` for the expected shape:

```sql
SELECT k.pidm
FROM edwprd.sdapplicants_ug a
JOIN edwprd.edwkeys k ON a.whkey = k.whkey
WHERE a.term = '202308';
```

## Usage

Once configured, run the scripts directly from the `nsc_student_tracker/` package directory. Each supports `--help` for the full list of options.

### Sending a request to NSC

**`upload_pipeline.py`** — runs the full send-side pipeline in one step: executes your base query, builds the StudentTracker request file, cleans and validates it, and uploads it over SFTP.

```bash
python upload_pipeline.py --sql-file sample_base_query.sql --report-type SE
```

`--report-type` is one of `CO`, `DA`, `PA`, `SE`. SFTP settings default to your `.env` values but can be overridden per-run, e.g. `--remote-dir /custom/remote`. Same for the search window, e.g. `--search-begin-date 20210801`.

**`validate_upload_file.py`** — checks a request file for correct formatting without uploading it. Useful for a dry run:

```bash
python validate_upload_file.py --file-name upload_sample_valid.txt --upload-dir ./uploads
```

### Receiving a report from NSC

**`download_pipeline.py`** — downloads a report file from NSC over SFTP and cleans it into Excel/CSV in one step:

```bash
python download_pipeline.py --file-name remote_file.csv --output-format excel
```

**`download_remote_file.py`** / **`process_downloaded_files.py`** — the same download-and-process steps run separately, if you want to inspect the raw file before cleaning it:

```bash
python download_remote_file.py --file-name remote_file.csv
python process_downloaded_files.py --file-name remote_file.csv
```

### Trying it out without real credentials

Before wiring up real Oracle/SFTP access, you can exercise the cleaning and validation logic against the synthetic sample data already in the repo:

```bash
python validate_upload_file.py --file-name upload_sample_valid.txt --upload-dir ./uploads
python process_downloaded_files.py --file-name download_sample.csv
```

(`uploads/upload_sample_valid.txt`, `uploads/upload_sample_invalid.txt`, and `downloads/download_sample.csv` all contain fabricated data — no real students.)

## Testing

```bash
pytest
```

Tests use their own generated fixtures (`tests/conftest.py`) and don't depend on the sample data files above.

## Alternate: using this as a dependency (no clone)

If you want `nsc_student_tracker` as a library in another project rather than working in a clone of this repo, install it from GitHub:

```bash
pip install git+https://github.com/GSU-Analytics/nsc_student_tracker.git@v0.1.7
```

Name a version, as above, so that a later release cannot change your project.

Then, from the directory where you want to work, scaffold it with the same scripts, sample data, and `.env.example`/`keys/`/`query_files/` folders described above:

```bash
mkdir my_nsc_workdir && cd my_nsc_workdir
nsc_copy_examples
```

Configuration works the same way from there — drop in your `.env`, RSA key, and base query as described in [Setup](#setup).
