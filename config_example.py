"""
This module contains configuration details used by LightOracleConnection class to establish a connection 
to an Oracle database. It specifies usernames, database names, hostnames, port numbers, and driver 
information required for establishing database connections.

Attributes:
    user (str): The username for the Oracle database connection.
    dir (str): The directory path where the Oracle Client libraries are located.
    dsn (str): The Data Source Name for the Oracle database connection.

Example usage with `oracle_connect.py`:
    from oracle_connect import LightOracleConnection
    import setup
    
    oracle_conn = LightOracleConnection(user=setup.oracle_user,
                                        dsn=setup.oracle_dsn,
                                        lib_dir=setup.lib_dir)
    oracle_conn.connect()


Note:
    Ensure that the driver specified in `driver` is installed and matches the version of your SQL Server.
    If the instantclient path is not in your Windows PATH, `lib_dir` should point to the location of the 
    Oracle Client libraries on your machine, required. Otherwise, set `lib_dir` to None.
"""

# Oracle Connection details
user = "username"
lib_dir = r"C:\path\to\instantclient"
dsn = 'dns:port/dbname'