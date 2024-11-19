# query/query_generator.py

class NSCQueryGenerator:
    """
    Generates SQL queries for NSC StudentTracker requests based on input parameters.
    """

    def __init__(self, today_date, report_type, search_begin_date):
        """
        Initializes the query generator with the necessary parameters.

        Parameters:
        - today_date: str, the current date in 'YYYYMMDD' format.
        - report_type: str, the report type, either 'SE' or 'PA'.
        - search_begin_date: str, the search begin date in 'YYYYMMDD' format.
        """
        self.today_date = today_date
        self.report_type = report_type
        self.search_begin_date = search_begin_date

    @staticmethod
    def read_sql_query(file_path):
        """
        Reads a SQL query from a file, removes the trailing semicolon (if any), and returns the query.

        Parameters:
        - file_path: str, path to the file containing the SQL query.

        Returns:
        - str: The SQL query string with trailing semicolon removed, if present.
        """
        with open(file_path, 'r') as f:
            query = f.read().strip()
        return query[:-1] if query.endswith(";") else query
    
    def validate_base_query(self, query_result):
        """
        Validates that the base query result is a list of seven-digit student numbers (PIDM).

        Parameters:
        - query_result: list, the result of executing the base query.

        Returns:
        - bool: True if the query result is valid, otherwise raises a ValueError.

        Raises:
        - ValueError: If the query result is invalid.
        """
        if not isinstance(query_result, list):
            raise ValueError("Base query result must be a list of student numbers (PIDM).")
        if not all(isinstance(pidm, int) and 1000000 <= pidm <= 9999999 for pidm in query_result):
            raise ValueError("Base query result must contain only 7-digit integer PIDM values.")
        return True

    def generate_general_sql_query(self, base_query):
        """
        Generates a general SQL query using a base query and instance parameters.

        Parameters:
        - base_query: str, the base SQL query to embed within the general query.

        Returns:
        - str: A formatted SQL query string.
        """
        sql_query = f"""
        WITH student_pidm AS (
            {base_query}
        )

        SELECT 'D1' AS H1,
            '' AS "001574",
            SUBSTR(i.spriden_first_name, 1, 20) AS "00",
            CASE
                WHEN SUBSTR(i.spriden_mi, 1, 1) IN ('.', '-', ',') THEN NULL
                ELSE SUBSTR(i.spriden_mi, 1, 1)
            END AS "Georgia State University",
            SUBSTR(i.spriden_last_name, 1, 20) AS "{self.today_date}",
            CASE
                WHEN (
                    (i.spriden_last_name LIKE '%Jr') OR (i.spriden_last_name LIKE '%Jr.') OR 
                    (i.spriden_last_name LIKE '%Sr') OR (i.spriden_last_name LIKE '%Sr.') OR 
                    (i.spriden_last_name LIKE '%I') OR (i.spriden_last_name LIKE '%V') OR 
                    (i.spriden_last_name LIKE '%,%') OR ((i.spriden_last_name LIKE '%.%') AND SUBSTR(i.spriden_last_name, 1, 3) <> 'St.')
                    OR LENGTH(p.spbpers_name_suffix) > 3
                ) THEN '*** - ' || p.spbpers_name_suffix
                WHEN p.spbpers_name_suffix IN ('JR', 'JR.', 'Jr.', 'jr', 'jr.', 'Jr,', 'Jr.,', 'J.r.', 'Junior') THEN 'Jr'
                WHEN p.spbpers_name_suffix IN ('SR', 'SR.', 'Sr.', 'sr', 'sr.', 'Sr,', 'Sr.,', 'Senior') THEN 'Sr'
                WHEN p.spbpers_name_suffix IN ('11', 'll', 'ii', '2nd', '2', 'Ii') THEN 'II'
                WHEN p.spbpers_name_suffix IN ('111', 'lll', 'lii', 'iii', '3rd', '3', 'III``', 'Iii') THEN 'III'
                WHEN p.spbpers_name_suffix IN ('IIII', '4th', 'I V', 'iv', 'Iv', 'lV', 'lv', 'IV.', '4') THEN 'IV'
                WHEN p.spbpers_name_suffix IN ('None', 'none', '?fix', 'BS', 'ESQ', 'Esq', 'Esq.', 'Sir', '`', 'I', 'Mr', 'Mr.', 'mr', 'Miss', 'Miss.', 'miss', 'ms', 'Ms', 'ms.', 'Ms.', 'Mrs.', 'Mrs', 'MS', 'BA', 'JD', 'J.D.', 'MBA', 'CPA', 'MSc', 'MSC', 'MA', 'MSW', 'M.S.W.', 'PHD', 'PhD', 'Ph.D.', 'RN', 'R.N.', 'DDS', 'MD', 'M.D.', 'Md', 'Dr.', 'RET', 'N/A', 'n/a', 'xx', 'Ahmaad') THEN NULL
                WHEN p.spbpers_name_suffix LIKE '?%' THEN NULL
                WHEN LOWER(p.spbpers_name_suffix) IN ('miss', 'mis.', 'miss.', 'mrs', 'mrs.', 'mr', 'mr.') THEN NULL
                WHEN i.spriden_last_name = p.spbpers_name_suffix THEN NULL
                ELSE p.spbpers_name_suffix
            END AS "{self.report_type}", -- SE or PA
            TO_CHAR(p.spbpers_birth_date, 'YYYYMMDD') AS "I",
            '{self.search_begin_date}' AS xx0, -- Search begin date
            '' AS "xx1",
            '001574' AS xx2,
            '00' AS xx3,
            i.spriden_pidm AS xx4
        FROM spriden@edw_banner_link i
        JOIN spbpers@edw_banner_link p
        ON i.spriden_pidm = p.spbpers_pidm
        JOIN student_pidm sp
        ON sp.pidm = i.spriden_pidm
        WHERE i.spriden_change_ind IS NULL
        AND LENGTH(SUBSTR(i.spriden_first_name, 1, 20)) >= 2
        AND i.spriden_first_name IS NOT NULL
        AND i.spriden_first_name NOT IN ('.', 'NFN')
        AND i.spriden_last_name IS NOT NULL
        AND i.spriden_last_name NOT IN ('.')
        AND p.spbpers_birth_date IS NOT NULL
        """
        return sql_query.strip()
