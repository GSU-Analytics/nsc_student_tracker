# setup.py

from setuptools import setup, find_packages

# Read the README file for the long description
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="nsc_student_tracker",
    version="0.1.5",
    author="Isaac Kerson",
    author_email="ikerson@gsu.edu",
    description="A package for processing NSC Student Tracker data and managing SFTP operations.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/GSU-Analytics/nsc_student_tracker",
    packages=find_packages(),
    include_package_data=True,
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.10',
    install_requires=[
        "pandas>=1.1.5",
        "numpy>=1.19.5",
        "openpyxl>=3.0.5",
        "paramiko>=2.7.2",
        "pytest>=6.2.1",
        "xlsxwriter>=3.1.1",
        "python-dotenv>=1.0.0",
        "lightoracle @ git+https://github.com/GSU-Analytics/light_conn.git#egg=lightoracle",
    ],
    package_data={
        'nsc_student_tracker': [
            '.env.example',
            'query_files/*.sql',
            'cleaned_files/*.xlsx',
            'downloads/*.csv',
            'uploads/*.txt',
            'keys/.gitkeep',
            'mappings/*.csv',
        ],
    },
    entry_points={
        "console_scripts": [
            "nsc_copy_examples=nsc_student_tracker.copy_examples:copy_examples_to",
        ],
    },
)
