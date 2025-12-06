# High-Score Arcade Game Application

A comprehensive Snake game application with SQL Server backend for managing high scores. This project demonstrates the use of SQL Server cursors within stored procedures for all database operations.

## Project Structure

```
.
├── database/
│   ├── 00_SetupDatabase.sql          # Database creation script
│   ├── 01_CreateTable.sql            # HighScores table DDL
│   ├── 02_InsertScore_StoredProcedure.sql    # INSERT stored procedure with cursor
│   ├── 03_GetTopScores_StoredProcedure.sql  # SELECT stored procedure with FAST_FORWARD cursor
│   ├── 04_DeleteOldScores_StoredProcedure.sql # DELETE stored procedure with UPDATABLE cursor
│   └── 05_AllScripts.sql             # Combined script (run all at once)
├── database_manager.py               # DatabaseManager class for SQL Server connections
├── snake_game.py                     # Main game application
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

## Phase 1: Database Design (DDL & DML)

### Database Schema

The `HighScores` table stores player scores with the following structure:

- **Id**: Primary key (auto-increment)
- **PlayerName**: Player's name (NVARCHAR(100))
- **Score**: Score value (INT, must be >= 0)
- **DateAchieved**: Timestamp when score was achieved (DATETIME2)

### Stored Procedures

#### 1. `sp_InsertScore` - INSERT with Cursor
- **Purpose**: Insert a new high score
- **Cursor Type**: Standard cursor
- **Justification**: Uses cursor to check for duplicate scores (same player, same score, same day) before insertion. This demonstrates cursor-based validation logic.

#### 2. `sp_GetTopScores` - SELECT with FAST_FORWARD, READ_ONLY Cursor
- **Purpose**: Retrieve top N high scores
- **Cursor Type**: FAST_FORWARD, READ_ONLY
- **Justification**: Uses optimized forward-only cursor to process and rank scores, building a result set with rank positions.

#### 3. `sp_DeleteOldScores` - DELETE with UPDATABLE Cursor
- **Purpose**: Delete scores older than specified days
- **Cursor Type**: UPDATABLE cursor
- **Justification**: Uses updatable cursor to delete records one by one, allowing for logging and audit trail of deleted records.

## Phase 2: Application Code Structure

### Technology Stack
- **Language**: Python 3.x
- **Game Framework**: Pygame
- **Database Driver**: pyodbc (ODBC Driver for SQL Server)

### DatabaseManager Class

The `DatabaseManager` class handles all database interactions:

- **Connection String Format**:
  - Windows Authentication:
    ```
    DRIVER={ODBC Driver 17 for SQL Server};SERVER=server_name;DATABASE=database_name;Trusted_Connection=yes;
    ```
  - SQL Authentication:
    ```
    DRIVER={ODBC Driver 17 for SQL Server};SERVER=server_name;DATABASE=database_name;UID=username;PWD=password;
    ```

- **Methods**:
  - `connect()`: Establish database connection
  - `disconnect()`: Close database connection
  - `execute_sp_InsertScore(player_name, score)`: Insert new score
  - `execute_sp_GetTopScores(top_count)`: Retrieve top scores
  - `execute_sp_DeleteOldScores(days_old)`: Delete old scores

### Game Application

The Snake game includes:
- Classic Snake gameplay
- Score tracking
- High score display
- Database integration for persistent high scores
- Player name input on game over

## Phase 3: Integration and Testing

### Setup Instructions

#### 1. Database Setup

1. **Install SQL Server Management Studio (SSMS)**
   - Download and install from Microsoft's website

2. **Create the Database**
   - Open SSMS and connect to your SQL Server instance
   - Execute `database/05_AllScripts.sql` (or run individual scripts in order)
   - This creates the database, table, and all stored procedures

3. **Verify Setup**
   ```sql
   USE HighScoreGameDB;
   EXEC sp_GetTopScores @TopCount = 10;
   ```

#### 2. Python Environment Setup

1. **Install Python 3.7+**
   - Download from python.org

2. **Install ODBC Driver**
   - Download and install "ODBC Driver 17 for SQL Server" from Microsoft
   - Or use "ODBC Driver 18 for SQL Server" (update connection string if needed)

3. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Database Connection**
   - Edit `snake_game.py` in the `main()` function
   - Update `SERVER` and `DATABASE` variables
   - Set `USE_WINDOWS_AUTH` to `True` for Windows Authentication or `False` for SQL Authentication

#### 3. Run the Application

```bash
python snake_game.py
```

### Function Calls in Application

The game integrates database calls as follows:

1. **On Game Start**:
   ```python
   db_manager.connect()
   game.load_high_scores()  # Calls execute_sp_GetTopScores(10)
   ```

2. **On Game Over**:
   ```python
   # Player enters name
   game.save_score(player_name, score)  # Calls execute_sp_InsertScore()
   game.load_high_scores()  # Reloads top scores
   ```

3. **View High Scores**:
   - Press 'H' during game or after game over
   - Displays results from `execute_sp_GetTopScores(10)`

4. **Cleanup Old Scores** (Manual):
   ```python
   db_manager.execute_sp_DeleteOldScores(30)  # Delete scores older than 30 days
   ```

### Expected Output

#### When a New Score is Saved:

1. **Console Output**:
   ```
   Successfully connected to SQL Server database: HighScoreGameDB
   Score inserted successfully: PlayerName - 150
   ```

2. **Database State**:
   - New record inserted into `HighScores` table
   - If duplicate (same player, same score, same day), insertion is prevented

3. **Application State**:
   - High scores list is refreshed
   - New score appears in top 10 if high enough

#### When High Scores List is Loaded:

1. **Console Output**:
   ```
   Successfully connected to SQL Server database: HighScoreGameDB
   ```

2. **Database Query**:
   - Executes `sp_GetTopScores` with cursor
   - Returns ranked list of top 10 scores

3. **Application Display**:
   - Shows ranked list: "1. PlayerName - Score (Date)"
   - Displays in-game overlay when 'H' is pressed
   - Updates automatically after new score is saved

### Testing Scenarios

1. **Insert Score Test**:
   ```python
   db_manager = DatabaseManager(server="localhost", database="HighScoreGameDB")
   db_manager.connect()
   db_manager.execute_sp_InsertScore("TestPlayer", 100)
   ```

2. **Get Top Scores Test**:
   ```python
   scores = db_manager.execute_sp_GetTopScores(10)
   for score in scores:
       print(f"{score['RankPosition']}. {score['PlayerName']} - {score['Score']}")
   ```

3. **Delete Old Scores Test**:
   ```python
   deleted_count = db_manager.execute_sp_DeleteOldScores(30)
   print(f"Deleted {deleted_count} records")
   ```

## Game Controls

- **Arrow Keys**: Move snake (Up, Down, Left, Right)
- **H**: Toggle high scores display
- **R**: Restart game (after game over)
- **ESC**: Quit game
- **Enter**: Submit player name (after game over)

## Troubleshooting

### Connection Issues

1. **"Driver not found" error**:
   - Install ODBC Driver 17 or 18 for SQL Server
   - Update connection string if using different driver version

2. **"Cannot connect to server"**:
   - Verify SQL Server is running
   - Check server name (use `localhost` or `localhost\\SQLEXPRESS` for named instances)
   - Verify database exists

3. **"Login failed"**:
   - Check Windows Authentication settings
   - Or verify SQL Authentication credentials

### Database Issues

1. **Stored procedures not found**:
   - Re-run `database/05_AllScripts.sql`
   - Verify you're connected to the correct database

2. **Table doesn't exist**:
   - Execute `database/01_CreateTable.sql`

## Notes

- All database operations use cursors as specified, even though simpler SQL statements would be more efficient
- The cursor implementations demonstrate various cursor types and their use cases
- The game can run without database connection (high scores won't be saved)
- Scores are validated to prevent duplicates on the same day for the same player

## License

This project is provided as-is for educational and demonstration purposes.

