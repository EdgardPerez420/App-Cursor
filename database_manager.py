"""
DatabaseManager Module
Handles all SQL Server database interactions using stored procedures with cursors.
"""

import pyodbc
from typing import List, Dict, Optional, Tuple
from datetime import datetime


class DatabaseManager:
    """
    Manages database connections and executes stored procedures for the high-score system.
    All database operations use stored procedures that implement SQL Server cursors.
    """
    
    def __init__(self, server: str, database: str, username: Optional[str] = None, 
                 password: Optional[str] = None, use_windows_auth: bool = True):
        """
        Initialize the DatabaseManager with connection parameters.
        
        Args:
            server: SQL Server instance name (e.g., 'localhost' or 'localhost\\SQLEXPRESS')
            database: Database name
            username: SQL Server username (required if use_windows_auth=False)
            password: SQL Server password (required if use_windows_auth=False)
            use_windows_auth: If True, uses Windows Authentication; otherwise uses SQL Authentication
        """
        self.server = server
        self.database = database
        self.username = username
        self.password = password
        self.use_windows_auth = use_windows_auth
        self.connection_string = self._build_connection_string()
        self.connection: Optional[pyodbc.Connection] = None
    
    def _build_connection_string(self) -> str:
        """
        Build the SQL Server connection string.
        
        Connection String Format for SQL Server:
        - Windows Authentication: 
          DRIVER={ODBC Driver 17 for SQL Server};SERVER=server_name;DATABASE=database_name;Trusted_Connection=yes;
        - SQL Authentication:
          DRIVER={ODBC Driver 17 for SQL Server};SERVER=server_name;DATABASE=database_name;UID=username;PWD=password;
        """
        driver = "{ODBC Driver 17 for SQL Server}"
        
        if self.use_windows_auth:
            # Windows Authentication connection string
            connection_string = (
                f"DRIVER={driver};"
                f"SERVER={self.server};"
                f"DATABASE={self.database};"
                f"Trusted_Connection=yes;"
            )
        else:
            # SQL Authentication connection string
            if not self.username or not self.password:
                raise ValueError("Username and password are required when using SQL Authentication")
            connection_string = (
                f"DRIVER={driver};"
                f"SERVER={self.server};"
                f"DATABASE={self.database};"
                f"UID={self.username};"
                f"PWD={self.password};"
            )
        
        return connection_string
    
    def connect(self) -> bool:
        """
        Establish connection to SQL Server database.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print(f"Successfully connected to SQL Server database: {self.database}")
            return True
        except pyodbc.Error as e:
            print(f"Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            print("Database connection closed.")
    
    def execute_sp_InsertScore(self, player_name: str, score: int) -> bool:
        """
        Execute the sp_InsertScore stored procedure to insert a new high score.
        This stored procedure uses a cursor to check for duplicate scores.
        
        Args:
            player_name: Name of the player
            score: Score achieved by the player
            
        Returns:
            True if score was inserted successfully, False otherwise
        """
        if not self.connection:
            print("Error: Not connected to database. Call connect() first.")
            return False
        
        try:
            cursor = self.connection.cursor()
            # Execute stored procedure with parameters
            cursor.execute("EXEC sp_InsertScore @PlayerName=?, @Score=?", player_name, score)
            self.connection.commit()
            cursor.close()
            print(f"Score inserted successfully: {player_name} - {score}")
            return True
        except pyodbc.Error as e:
            print(f"Error executing sp_InsertScore: {e}")
            self.connection.rollback()
            return False
    
    def execute_sp_GetTopScores(self, top_count: int = 10) -> List[Dict]:
        """
        Execute the sp_GetTopScores stored procedure to retrieve top scores.
        This stored procedure uses a FAST_FORWARD, READ_ONLY cursor.
        
        Args:
            top_count: Number of top scores to retrieve (default: 10)
            
        Returns:
            List of dictionaries containing score information:
            [{'RankPosition': int, 'PlayerName': str, 'Score': int, 'DateAchieved': datetime, 'FormattedDate': str}]
        """
        if not self.connection:
            print("Error: Not connected to database. Call connect() first.")
            return []
        
        try:
            cursor = self.connection.cursor()
            # Execute stored procedure with parameter
            cursor.execute("EXEC sp_GetTopScores @TopCount=?", top_count)
            
            # Fetch all results
            columns = [column[0] for column in cursor.description]
            results = []
            
            for row in cursor.fetchall():
                result_dict = dict(zip(columns, row))
                results.append(result_dict)
            
            cursor.close()
            return results
        except pyodbc.Error as e:
            print(f"Error executing sp_GetTopScores: {e}")
            return []
    
    def execute_sp_DeleteOldScores(self, days_old: int = 30) -> int:
        """
        Execute the sp_DeleteOldScores stored procedure to delete old scores.
        This stored procedure uses an UPDATABLE cursor.
        
        Args:
            days_old: Number of days old scores should be before deletion (default: 30)
            
        Returns:
            Number of records deleted
        """
        if not self.connection:
            print("Error: Not connected to database. Call connect() first.")
            return 0
        
        try:
            cursor = self.connection.cursor()
            # Execute stored procedure with parameter
            cursor.execute("EXEC sp_DeleteOldScores @DaysOld=?", days_old)
            
            # Fetch the result (deleted count)
            result = cursor.fetchone()
            deleted_count = result[0] if result else 0
            
            self.connection.commit()
            cursor.close()
            print(f"Deleted {deleted_count} old score record(s).")
            return deleted_count
        except pyodbc.Error as e:
            print(f"Error executing sp_DeleteOldScores: {e}")
            self.connection.rollback()
            return 0
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

