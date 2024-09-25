# mappings/cleaner_mappings.py

"""
This module contains mappings used for cleaning and recoding data in the NSCDataProcessor class.
"""

# Dictionary to map original column names to new column names
column_mappings = {
    'First Name': 'FN',
    'Middle Initial': 'MI',
    'Last Name': 'LN',
    'Name Suffix': 'NSuffix',
    'Record Found Y/N': 'Found',
    'Search Date': 'SearchDate',
    'College Code/Branch': 'Coll.Code',
    'College Name': 'Coll',
    'College State': 'Coll.State',
    '2 year / 4 year': 'Coll.24',
    '2-year / 4-year': 'Coll.24',  # Including possible variation in column name
    'Public / Private': 'Coll.Type',
    'Enrollment Begin': 'Enroll.Begin',
    'Enrollment End': 'Enroll.End',
    'Enrollment Status': 'Enroll.Stat',
    'Class Level': 'Class',
    'Enrollment Major 1': 'Enroll.Major1',
    'Enrollment CIP 1': 'Enroll.Major1.CIP',
    'Enrollment Major 2': 'Enroll.Major2',
    'Enrollment CIP 2': 'Enroll.Major2.CIP',
    'Graduated?': 'Grad',
    'Graduation Date': 'Grad.Date',
    'Degree Title': 'Degree.Title',
    'Degree Major 1': 'Degree.Major1',
    'Degree CIP 1': 'Degree.Major1.CIP',
    'Degree Major 2': 'Degree.Major2',
    'Degree CIP 2': 'Degree.Major2.CIP',
    'Degree Major 3': 'Degree.Major3',
    'Degree CIP 3': 'Degree.Major3.CIP',
    'Degree Major 4': 'Degree.Major4',
    'Degree CIP 4': 'Degree.Major4.CIP',
    'College Sequence': 'Coll.Seq',
    'Requester Return Field': 'Requester Return Field',  # Ensure this column is included
}

# Dictionary to map enrollment status codes to descriptive text
enroll_stat_recode = {
    "A": "Leave of Absence",
    "D": "Deceased",
    "F": "Full-Time",
    "H": "Half-Time",
    "L": "Less Than Half-Time",
    "Q": "Three-Quarter Time",
    "W": "Withdrawn",
    # Add any other status codes if they exist
}

# Dictionary to map class level codes to descriptive text
class_level_recode = {
    "A": "Associates",
    "B": "Bachelors",
    "C": "Certificate - UG",
    "D": "Doctoral",
    "F": "Freshman",
    "G": "Unspecified - GR",
    "J": "Junior",
    "L": "First Professional - GR",
    "M": "Masters",
    "N": "Unspecified - UG",
    "P": "Postdoctorate",
    "R": "Senior",
    "S": "Sophomore",
    "T": "Post Bacc Certificate",
    # Add any other class levels if they exist
}

# Term ranges for recoding terms based on enrollment dates
term_ranges = [
    (1, 4, '01'),   # January to April → Term '01' (Spring)
    (5, 7, '05'),   # May to July → Term '05' (Summer)
    (8, 12, '08')   # August to December → Term '08' (Fall)
]
