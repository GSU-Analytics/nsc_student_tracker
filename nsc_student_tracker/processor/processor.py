# processor/processor.py

import os
import re
import numpy as np
import pandas as pd
from importlib.resources import files
from nsc_student_tracker.mappings.cleaner_mappings import (
    column_mappings,
    enroll_stat_recode,
    class_level_recode,
    term_ranges,
)

class NSCDataProcessor():
    """
    Processes NSC data for analysis and reporting.
    """

    def __init__(self):
            # Dynamically resolve the path to STEMList2022.csv
            self.STEM_LIST_FILEPATH = str(files("nsc_student_tracker.mappings").joinpath("STEMList2022.csv"))

    @staticmethod
    def clean_cip_code(x):
        """
        Cleans CIP code values by converting them to integers.
        
        Parameters:
        - x: The value to clean (can be float, int, or string)
        
        Returns:
        - str: A string representation of the integer value, or empty string for invalid/empty values
        """
        if pd.notnull(x) and x not in (0, '0', ''):
            try:
                # Convert to float first to handle decimal values, then to int to remove decimal part
                return str(int(float(x)))
            except (ValueError, TypeError):
                return ''
        return ''


    def load_and_clean_data(self, filepath):
        """
        Load the CSV file and perform basic cleaning.
        - Convert date columns to proper datetime format.
        - Handle missing values.
        - Convert CIP code columns to strings without decimals.
        """
        # Load the CSV file
        df = pd.read_csv(filepath, dtype={'Requester Return Field': str}, low_memory=False)

        # Convert time columns to datetime
        df['Search Date'] = pd.to_datetime(df['Search Date'], format='%Y%m%d', errors='coerce').dt.date
        df['Enrollment Begin'] = pd.to_datetime(df['Enrollment Begin'], format='%Y%m%d', errors='coerce').dt.date
        df['Enrollment End'] = pd.to_datetime(df['Enrollment End'], format='%Y%m%d', errors='coerce').dt.date
        df['Graduation Date'] = pd.to_datetime(df['Graduation Date'], format='%Y%m%d', errors='coerce').dt.date

        # Strip leading/trailing whitespace from column names
        df.columns = df.columns.str.strip()

        # Handle missing string values
        df.loc[:, df.select_dtypes(include=['object']).columns] = df.select_dtypes(include=['object']).fillna('')

        # Handle missing numeric values
        df.loc[:, df.select_dtypes(include=['float64', 'int64']).columns] = df.select_dtypes(include=['float64', 'int64']).fillna(0)

        # Apply CIP code cleaning to all relevant columns
        cip_columns = [col for col in df.columns if 'CIP' in col]
        for col in cip_columns:
            df[col] = df[col].apply(self.clean_cip_code)

        return df

    def rename_columns(self, df):
        """
        Rename columns based on the provided mappings and extract substrings where needed.
        """
        df.drop(columns=['Your Unique Identifier'], inplace=True, errors='ignore')  # Drop unnecessary column
        df.rename(columns=column_mappings, inplace=True)

        if 'Requester Return Field' in df.columns:
            if df['Requester Return Field'].notna().all() and df['Requester Return Field'].str.contains(r'\.').all():
                df[['PIDM', 'GSU.Cohort']] = df['Requester Return Field'].str.split('.', expand=True)
                df.drop(columns=['Requester Return Field'], inplace=True, errors='ignore')
            else:
                df.rename(columns={'Requester Return Field': 'PIDM'}, inplace=True)

        return df

    def parse_degree_titles(self, df_grads):
        """
        Classify degree titles based on patterns found in the Degree.Title column.
        This function applies only to graduates (Grad == 'Y').
        """
        # Make an explicit copy of the dataframe
        df_grads = df_grads.copy()

        # Associate Degree detection
        df_grads['Degree.Assoc'] = df_grads['Degree.Title'].apply(
            lambda x: 1 if re.search(r'ASSOC|^SSOCIATE|A\.S|A\. A|AAS|\(AS\)|\(AA\)|^AS |^AA |^AS$|^AA$|^AS-|^AA-|^AGS$|^AA', str(x), re.IGNORECASE) else 0)

        # Bachelor Degree detection
        df_grads['Degree.Bach'] = df_grads['Degree.Title'].apply(
            lambda x: 1 if re.search(r'BACH|^ARTIUM B|B\.A|B\.S|A\.B\.|^BA|^BS|^AB$|ACHELOR|^B A|^B S|BBA|B B A|^BFA|^RN TO BSN|^ASN TO BSN|^BGS$|^B\.G\.S\.|^BME$|^BM$|^BIS$', str(x), re.IGNORECASE)
            and not re.search(r'^BASIC|JURIS|^M\.B\.A\.|/MASTER|POST BACH', str(x), re.IGNORECASE) else 0)

        # Master Degree detection
        df_grads['Degree.Mast'] = df_grads['Degree.Title'].apply(
            lambda x: 1 if re.search(r'ASTER|Master|^MASTER|/MASTER|^ARTIUM M|^MA|^MS|^MB|^MP|^MF|^MM|M\.A|M\.S|M\.B|M\.P|M\.F|M A|M S|M B|M P|M F|M M|MBA|ED\.M|MDIV|MHA|MIS|LLM|M OF BUSINESS|LL\. M|M ED|MHS|MOT', str(x), re.IGNORECASE)
            and not re.search(r'OST MASTER|CERTIFICATE OF MASTERY|^MANAGEMENT|^MARKETING|^CERT GLOBAL', str(x), re.IGNORECASE) else 0)

        # Doctorate Degree detection
        df_grads['Degree.Doct'] = df_grads['Degree.Title'].apply(
            lambda x: 1 if re.search(r'^D|DOCTOR|^OCTOR|DR |PHD|PH D|P H D|PH\.D|P\.H\.D|^JD|^J D|^J\.D|^J\. D|^MD$|^M D|^M\.D|^M\. D|^EDD|ED\.D|ED\. D|^PHARMD$|PHARM\.D|PHARM\. D|^AU|^OD$|^O\.D\.|^EDS|ED\.S|ED\. S|ED SPECIALIST', str(x), re.IGNORECASE)
            and not re.search(r'^DIPLOMA|DIGITAL PAINTING|POSTDOC', str(x), re.IGNORECASE) else 0)

        # Certificate detection
        df_grads['Degree.Cert'] = df_grads['Degree.Title'].apply(
            lambda x: 1 if re.search(r'CERT|^CRT|^CTF', str(x), re.IGNORECASE)
            and not re.search(r'EDUCATION SPECIALIST', str(x), re.IGNORECASE) else 0)

        # Recoding parsed degree titles into a single column 'Degree.Coded'
        df_grads['Degree.Coded'] = df_grads.apply(lambda row: 'Associate' if row['Degree.Assoc'] == 1 else
                                                  'Bachelor' if row['Degree.Bach'] == 1 else
                                                  'Master' if row['Degree.Mast'] == 1 else
                                                  'Doctoral' if row['Degree.Doct'] == 1 else
                                                  'Certificate' if row['Degree.Cert'] == 1 else
                                                  'Other' if pd.notnull(row['Degree.Title']) else pd.NA, axis=1)

        return df_grads

    def assign_stem_cip_codes(self, df, stem_cip_filepath, column_mapping):
        """
        Assign STEM designation based on CIP codes in the dataframe.
        The `stem_cip_filepath` is the file path to a CSV containing STEM-designated CIP codes.
        """
        # Load the STEM CIP list from the CSV
        stem_cip_df = pd.read_csv(stem_cip_filepath, usecols=['2020 CIP Code'])

        # Convert the CIP codes to strings and clean them
        stem_cip_df['2020 CIP Code'] = stem_cip_df['2020 CIP Code'].astype(str).str.replace('.', '').str.strip()
        # Convert the STEM CIP list into a set for efficient lookup
        stem_cip_list = set(stem_cip_df['2020 CIP Code'].tolist())

        # Function to determine if a CIP code is a STEM code
        def is_stem(cip_code):
            if pd.notnull(cip_code):
                cip_code = str(cip_code).replace('.', '').strip()
                return cip_code in stem_cip_list
            else:
                return False

        # Iterate over the column mappings and apply the STEM designation
        for target_col, new_col in column_mapping.items():
            df[new_col] = df[target_col].apply(is_stem).astype(int)

        return df

    def recode_first_term(self, df, pidm_col, term_col, coll_code_col):
        """
        Recode the first enrollment term for each student at each institution.
        Adds a new column 'First.Enroll.Ind' indicating the first enrollment.
        """
        # Group by PIDM and Coll.Code and find the earliest term
        first_term_df = df.groupby([pidm_col, coll_code_col])[term_col].min().reset_index()
        first_term_df['First.Enroll.Ind'] = 1  # Indicator for first enrollment

        # Merge to find the first enrollment term for each student at each institution
        df = df.merge(first_term_df, on=[pidm_col, coll_code_col, term_col], how='left')
        df['First.Enroll.Ind'] = df['First.Enroll.Ind'].fillna(0).astype(int)

        return df

    def recode_first_non_gsu_term(self, df, pidm_col, term_col, coll_code_col, gsu_prefix='001574'):
        """
        Recode the first non-GSU enrollment term for each student.
        Adds a new column 'First.NonGSU.Ind' indicating the first non-GSU enrollment.
        """
        # Filter out GSU rows
        non_gsu_df = df[~df[coll_code_col].str.startswith(gsu_prefix)].copy()

        # Group by PIDM and find the earliest term for non-GSU institutions
        first_non_gsu_df = non_gsu_df.groupby(pidm_col)[term_col].min().reset_index()
        first_non_gsu_df['First.NonGSU.Ind'] = 1  # Indicator for first non-GSU enrollment

        # Merge to find the first non-GSU enrollment term for each student
        df = df.merge(first_non_gsu_df, on=[pidm_col, term_col], how='left')
        df['First.NonGSU.Ind'] = df['First.NonGSU.Ind'].fillna(0).astype(int)

        return df

    def recode_status(self, df):
        """
        Recode the enrollment status column to a more readable format.
        """
        df = df.copy()
        # Recode the Enroll.Stat column
        df['Enroll.Stat1'] = df['Enroll.Stat'].map(enroll_stat_recode)
        return df

    def recode_class(self, df):
        """
        Recode the class level column to a more readable format.
        """
        df = df.copy()
        df['Class1'] = df['Class'].map(class_level_recode)
        return df

    def recode_term(self, df, column_mapping, term_ranges=term_ranges):
        """
        Recode the term based on the month using dynamic ranges for specified columns.
        """
        def get_term(date):
            if pd.isna(date):
                return np.nan
            month = date.month
            year = date.year

            # Loop through the term ranges to find which one matches the month
            for start_month, end_month, term_code in term_ranges:
                if start_month <= month <= end_month:
                    return f"{year}{term_code}"
            return np.nan  # Fallback if no range matches

        # Iterate over the column_mapping dictionary to recode each specified column
        for target_col, new_col in column_mapping.items():
            df[new_col] = df[target_col].apply(get_term)

        return df

    def filter_graduate_records(self, df):
        """
        Filter the data to include only graduate records where Grad == 'Y'.
        """
        return df[df['Grad'] == 'Y'].copy()

    def filter_enrollment_records(self, df):
        """
        Filter the data to include only enrollment records where Grad == 'N' and Found == 'Y'.
        """
        return df[(df['Grad'] == 'N') & (df['Found'] == 'Y')].copy()

    def export_to_csv(self, df, df_grads, df_enrollment, output_directory, base_name):
        """
        Exports the data frames to separate CSV files in the specified directory with descriptive names.
        
        Args:
            df (DataFrame): The complete cleaned DataFrame.
            df_grads (DataFrame): The filtered graduates DataFrame.
            df_enrollment (DataFrame): The filtered enrollment DataFrame.
            output_directory (str): Path to the output directory.
            base_name (str): The base name of the input file (without extension).
        """
        os.makedirs(output_directory, exist_ok=True)
        
        # Generate descriptive file names
        all_data_filename = f"{base_name}_all_data.csv"
        grads_filename = f"{base_name}_graduates.csv"
        enrollment_filename = f"{base_name}_enrollment.csv"
        
        # Save data frames to CSV
        df.to_csv(os.path.join(output_directory, all_data_filename), index=False)
        df_grads.to_csv(os.path.join(output_directory, grads_filename), index=False)
        df_enrollment.to_csv(os.path.join(output_directory, enrollment_filename), index=False)


    def export_to_excel(self, df, df_grads, df_enrollment, output_directory, base_name):
        """
        Exports the data frames to an Excel workbook with separate sheets and a descriptive name.
        
        Args:
            df (DataFrame): The complete cleaned DataFrame.
            df_grads (DataFrame): The filtered graduates DataFrame.
            df_enrollment (DataFrame): The filtered enrollment DataFrame.
            output_directory (str): Path to the output directory.
            base_name (str): The base name of the input file (without extension).
        """
        os.makedirs(output_directory, exist_ok=True)
        
        # Generate descriptive Excel file name
        excel_filename = f"{base_name}_cleaned_data.xlsx"
        output_filepath = os.path.join(output_directory, excel_filename)
        
        # Save data frames to Excel with separate sheets
        with pd.ExcelWriter(output_filepath, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name='All Data', index=False)
            df_grads.to_excel(writer, sheet_name='Graduates', index=False)
            df_enrollment.to_excel(writer, sheet_name='Enrollment', index=False)

    def process_nsc_data(self, input_filepath, output_path, output_format='excel'):
        """
        Encapsulates the entire process of loading, cleaning, processing,
        and exporting the NSC data to CSV files or an Excel workbook.
        
        Args:
            input_filepath (str): Path to the input CSV file.
            output_path (str): Path to the output directory.
            output_format (str): Format for saving the output, either 'csv' or 'excel'.
        """
        # Extract base name from the input file
        base_name = os.path.splitext(os.path.basename(input_filepath))[0]
        
        # Load and clean data
        df = self.load_and_clean_data(input_filepath)

        # Rename columns
        df = self.rename_columns(df)

        # Filter graduate records and apply degree parsing to graduates only
        df_grads = self.filter_graduate_records(df)
        df_grads = self.parse_degree_titles(df_grads)
        df_grads = self.assign_stem_cip_codes(df_grads, self.STEM_LIST_FILEPATH, column_mapping={'Degree.Major1.CIP': 'Grad.STEM.Ind'})
        df_grads = self.recode_term(df_grads, column_mapping={'Grad.Date': 'Grad.Term'})

        # Filter enrollment records (no degree parsing applied here)
        df_enrollment = self.filter_enrollment_records(df)
        df_enrollment = self.recode_status(df_enrollment)
        df_enrollment = self.recode_class(df_enrollment)
        df_enrollment = self.assign_stem_cip_codes(df_enrollment, self.STEM_LIST_FILEPATH, column_mapping={'Enroll.Major1.CIP': 'Enrl.STEM.Ind'})
        df_enrollment = self.recode_term(df_enrollment, column_mapping={'Enroll.Begin': 'Enroll.Term'})
        df_enrollment = self.recode_first_term(df_enrollment, 'PIDM', 'Enroll.Term', 'Coll.Code')
        df_enrollment = self.recode_first_non_gsu_term(df_enrollment, 'PIDM', 'Enroll.Term', 'Coll.Code')

        # Export to CSV or Excel based on the format specified
        if output_format.lower() == 'csv':
            self.export_to_csv(df, df_grads, df_enrollment, output_path, base_name)
        elif output_format.lower() == 'excel':
            self.export_to_excel(df, df_grads, df_enrollment, output_path, base_name)
        else:
            raise ValueError("Invalid output format. Please specify 'csv' or 'excel'.")