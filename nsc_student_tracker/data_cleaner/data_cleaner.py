# data_cleaning/data_cleaner.py

import pandas as pd
import re
import unicodedata
from datetime import datetime

class DataCleaner:
    """
    Cleans and preprocesses data before saving or further processing.
    """

    def __init__(self):
        pass  # No initialization parameters needed for now

    def clean_all_columns(self, df):
        """
        Applies all cleaning functions to the DataFrame to clean various columns.

        Parameters:
        - df: pandas.DataFrame, the original DataFrame to clean.

        Returns:
        - pandas.DataFrame: The cleaned DataFrame with all cleaning functions applied.
        """
        # Define column names based on the unique structure
        first_name_col = df.columns[2]
        middle_initial_col = df.columns[3]
        last_name_col = df.columns[4]
        suffix_col = df.columns[5]
        dob_col = df.columns[6]

        # Normalize columns to NFC format
        df = self.normalize_column(df, first_name_col)
        df = self.normalize_column(df, last_name_col)
        df = self.normalize_column(df, middle_initial_col)
        df = self.normalize_column(df, suffix_col)

        # Clean first names containing 'NFN'
        df = self.clean_first_name_nfn(df, first_name_col)
        # Clean last names containing 'NLN'
        df = self.clean_last_name_nln(df, last_name_col)
        # Clean first names containing numeric values or special characters
        df = self.clean_name_non_alpha(df, first_name_col)
        # Clean last names containing numeric values or special characters
        df = self.clean_name_non_alpha(df, last_name_col)
        # Clean missing date of birth
        df = self.clean_missing_dob(df, dob_col)
        # Clean non-alphabetic characters in middle initials
        df = self.clean_middle_initial_non_alpha(df, middle_initial_col)
        # Clean valid suffixes in the suffix column
        df = self.clean_valid_suffixes(df, suffix_col)
        # Clean missing first names
        df = self.clean_missing_name(df, first_name_col)
        # Clean missing last names
        df = self.clean_missing_name(df, last_name_col)

        return df

    def normalize_column(self, df, column_name):
        """
        Normalizes the specified column in the DataFrame to standard Unicode format (NFC).

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to normalize.
        - column_name: str, the name of the column to normalize.

        Returns:
        - pandas.DataFrame: The DataFrame with the normalized column.
        """
        df[column_name] = df[column_name].apply(
            lambda x: unicodedata.normalize('NFC', x) if isinstance(x, str) else x
        )
        return df

    def clean_valid_suffixes(self, df, column_name):
        """
        Cleans the specified column by ensuring only valid name suffixes are present.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to clean.
        - column_name: str, the name of the column to clean.

        Returns:
        - pandas.DataFrame: The DataFrame with the cleaned column.
        """
        # Set of valid suffixes
        valid_values = {'Jr', 'Sr', 'II', 'III', 'IV'}

        # Clean the column by keeping only valid values
        df[column_name] = df[column_name].apply(lambda x: x if x in valid_values else '')

        return df

    def clean_missing_name(self, df, column_name):
        """
        Cleans the specified column by removing rows where the name is missing (NaN, empty, or whitespace).

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to check for missing values.
        - column_name: str, the name of the column to check.

        Returns:
        - pandas.DataFrame: A DataFrame with rows where the name is not missing.
        """
        # Detect rows with missing, empty, or whitespace-only names
        missing_mask = df[column_name].isnull() | df[column_name].str.strip().eq('')

        # Return DataFrame with rows that have non-missing names
        df_cleaned = df[~missing_mask].copy()
        return df_cleaned

    def clean_first_name_nfn(self, df, column_name):
        """
        Cleans the specified column by removing rows where the first name contains 'NFN'.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to clean.
        - column_name: str, the name of the column to check for 'NFN'.

        Returns:
        - pandas.DataFrame: A DataFrame with rows where the first name does not contain 'NFN'.
        """
        df_cleaned = df[~df[column_name].str.contains('NFN', case=False, na=False)].copy()
        return df_cleaned
    
    def clean_last_name_nln(self, df, column_name):
        """
        Cleans the specified column by removing rows where the last name contains 'NLN', case-insensitive.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to clean.
        - column_name: str, the name of the column to check for 'NLN'.

        Returns:
        - pandas.DataFrame: A DataFrame with rows where the last name does not contain 'NLN'.
        """
        # Use case=False to make the check case-insensitive
        df_cleaned = df[~df[column_name].str.contains('NLN', case=False, na=False)].copy()
        return df_cleaned

    def clean_name_non_alpha(self, df, column_name):
        """
        Cleans the specified column by removing any characters that are not alphabetic, apostrophes, or hyphens.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to clean.
        - column_name: str, the name of the column to clean.

        Returns:
        - pandas.DataFrame: The DataFrame with the specified column cleaned of invalid characters.
        """
        # Define the regex pattern to allow only letters, apostrophes, and hyphens
        pattern = r"[^a-zA-Z'-]"

        # Clean each string by removing the invalid characters
        df[column_name] = df[column_name].apply(
            lambda x: re.sub(pattern, '', x) if isinstance(x, str) else x
        )

        return df

    def clean_missing_dob(self, df, column_name):
        """
        Cleans the specified column by removing rows with missing values in the Date of Birth column.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the Date of Birth column.
        - column_name: str, the name of the column to check for missing values.

        Returns:
        - pandas.DataFrame: A DataFrame with rows that have non-missing Date of Birth.
        """
        df_cleaned = df[df[column_name].notnull()].copy()
        return df_cleaned

    def clean_middle_initial_non_alpha(self, df, column_name):
        """
        Cleans the specified column by removing any non-alphabetic characters in the middle initial.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the column to clean.
        - column_name: str, the name of the column to clean.

        Returns:
        - pandas.DataFrame: The DataFrame with the specified column cleaned of non-alphabetic characters.
        """
        # Define the regex pattern to allow only alphabetic characters
        pattern = r"[^a-zA-Z]"

        # Clean each string by removing the invalid characters
        df[column_name] = df[column_name].apply(
            lambda x: re.sub(pattern, '', x) if isinstance(x, str) else x
        )

        return df

    def clean_invalid_dob(self, df, column_name, min_age=16):
        """
        Cleans the specified column by removing rows where the Date of Birth implies the student is under a certain age.

        Parameters:
        - df: pandas.DataFrame, the DataFrame containing the Date of Birth column.
        - column_name: str, the name of the Date of Birth column.
        - min_age: int, the minimum age threshold.

        Returns:
        - pandas.DataFrame: A DataFrame with rows where the student meets the minimum age requirement.
        """
        # Convert Date of Birth to datetime
        df['DOB'] = pd.to_datetime(df[column_name], format='%Y%m%d', errors='coerce')

        # Calculate age
        today = datetime.today()
        df['Age'] = df['DOB'].apply(
            lambda x: (today.year - x.year - ((today.month, today.day) < (x.month, x.day))) if pd.notnull(x) else None
        )

        # Filter out rows where age is less than min_age
        df_cleaned = df[df['Age'] >= min_age].copy()

        # Drop temporary columns
        df_cleaned.drop(columns=['DOB', 'Age'], inplace=True)

        return df_cleaned

    def remove_duplicate_records(self, df, subset_columns):
        """
        Removes duplicate records based on specified subset of columns.

        Parameters:
        - df: pandas.DataFrame, the DataFrame to process.
        - subset_columns: list, list of column names to consider for identifying duplicates.

        Returns:
        - pandas.DataFrame: The DataFrame with duplicates removed.
        """
        df_cleaned = df.drop_duplicates(subset=subset_columns).copy()
        return df_cleaned
