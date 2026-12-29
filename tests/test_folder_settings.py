"""Folder settings are optional: without them every script keeps its original defaults."""
import inspect
import os
import runpy
import sys
from pathlib import Path

import pytest

import nsc_student_tracker as nst

SCRIPTS = Path(__file__).resolve().parents[1] / "nsc_student_tracker"
FOLDERS = {
    "upload_pipeline.py": {"query_dir": ("NSC_QUERY_DIR", "./query_files"), "upload_dir": ("NSC_REQUEST_DIR", "./uploads")},
    "validate_upload_file.py": {"upload_dir": ("NSC_REQUEST_DIR", "./uploads")},
    "download_remote_file.py": {"local_downloads_dir": ("NSC_REPORT_DIR", "./downloads")},
    "download_pipeline.py": {"local_downloads_dir": ("NSC_REPORT_DIR", "./downloads"), "cleaned_files_dir": ("NSC_CLEANED_DIR", "./cleaned_files")},
    "process_downloaded_files.py": {"downloads_dir": ("NSC_REPORT_DIR", "./downloads"), "cleaned_files_dir": ("NSC_CLEANED_DIR", "./cleaned_files")},
}
CASES = [(script, option, key, default) for script, options in FOLDERS.items() for option, (key, default) in options.items()]


def parsed(script, monkeypatch, *extra):
    """Run a script up to argument parsing and return the parsed arguments."""
    import argparse

    class Stop(Exception):
        pass

    real, seen = argparse.ArgumentParser.parse_args, {}

    def parse(self, *args, **kwargs):
        seen.update(vars(real(self, *args, **kwargs)))
        raise Stop

    argv = [script, "--file-name", "x"] if script != "upload_pipeline.py" else [script, "--sql-file", "x", "--report-type", "SE"]
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(argparse.ArgumentParser, "parse_args", parse)
        m.setattr("dotenv.load_dotenv", lambda *a, **k: False)
        m.setattr(sys, "argv", argv + list(extra))
        runpy.run_path(str(SCRIPTS / script), run_name="__main__")
    return seen


@pytest.fixture(autouse=True)
def no_settings(monkeypatch):
    for key in list(os.environ):
        if key.startswith("NSC_"):
            monkeypatch.delenv(key)


@pytest.mark.parametrize("script,option,key,default", CASES)
def test_default_is_unchanged(script, option, key, default, monkeypatch):
    assert parsed(script, monkeypatch)[option] == default


@pytest.mark.parametrize("script,option,key,default", CASES)
def test_setting_is_used_and_option_wins(script, option, key, default, monkeypatch):
    monkeypatch.setenv(key, "~/nsc")
    assert parsed(script, monkeypatch)[option] == os.path.expanduser("~/nsc")
    assert parsed(script, monkeypatch, "--" + option.replace("_", "-"), "/other")[option] == "/other"


def test_class_arguments_are_unchanged():
    def names(function):
        return list(inspect.signature(function).parameters)

    assert names(nst.FileManager.download_named_files)[1:3] == ["remote_dir", "local_dir"]
    assert names(nst.FileManager.save_to_tab_separated_file) == ["self", "df", "today_date", "folder_path", "filename", "report_type"]
    assert names(nst.NSCDataProcessor.process_nsc_data)[1:3] == ["input_filepath", "output_path"]
    assert names(nst.Validator.validate_file)[1:] == ["filepath"]
