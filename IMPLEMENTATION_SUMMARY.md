# Implementation Summary

## Overview

This project implements a complete high-score arcade game application (Snake game) with SQL Server backend, following a strict multi-phase plan with all database interactions performed exclusively using SQL Server CURSORS within stored procedures.

## Phase 1: Database Design (DDL & DML) ✓

### 1.1 CREATE TABLE Script

**File**: `database/01_CreateTable.sql`

Creates the `HighScores` table with:
- `Id` (INT, IDENTITY, PRIMARY KEY)
- `PlayerName` (NVARCHAR(100), NOT NULL)
- `Score` (INT, NOT NULL, CHECK >= 0)
- `DateAchieved` (DATETIME2, NOT NULL, DEFAULT GETDATE())

Includes indexes on `Score` (DESC) and `DateAchieved` for performance.

### 1.2 INSERT Stored Procedure with Cursor

**File**: `database/02_InsertScore_StoredProcedure.sql`

**Procedure**: `sp_InsertScore`

**Cursor Justification**: 
- Uses a cursor to check for duplicate scores (same player, same score, same day)
- Allows for future enhancements like business logic validation
- Demonstrates cursor-based record checking before insertion

**Parameters**:
- `@PlayerName` (NVARCHAR(100))
- `@Score` (INT)

**Functionality**:
1. Validates input parameters
2. Opens cursor to check for duplicate entries
3. If no duplicate found, inserts new score
4. Returns error if duplicate detected

### 1.3 SELECT Stored Procedure with FAST_FORWARD, READ_ONLY Cursor

**File**: `database/03_GetTopScores_StoredProcedure.sql`

**Procedure**: `sp_GetTopScores`

**Cursor Type**: `FAST_FORWARD, READ_ONLY`

**Cursor Justification**:
- FAST_FORWARD is optimized for forward-only, read-only operations
- Allows processing scores one at a time for ranking logic
- Enables building result set with custom rank positions

**Parameters**:
- `@TopCount` (INT, default: 10)

**Functionality**:
1. Creates temporary table for results
2. Opens FAST_FORWARD, READ_ONLY cursor on top N scores
3. Iterates through cursor, assigning rank positions
4. Returns ranked results with formatted dates

### 1.4 DELETE Stored Procedure with UPDATABLE Cursor

**File**: `database/04_DeleteOldScores_StoredProcedure.sql`

**Procedure**: `sp_DeleteOldScores`

**Cursor Type**: `UPDATABLE` (with `FOR UPDATE`)

**Cursor Justification**:
- Allows logging each deleted record before deletion
- Enables conditional deletion logic per record
- Provides audit trail capability

**Parameters**:
- `@DaysOld` (INT, default: 30)

**Functionality**:
1. Calculates cutoff date
2. Opens UPDATABLE cursor on old records
3. Logs each record before deletion
4. Deletes using `WHERE CURRENT OF cursor`
5. Returns count of deleted records

## Phase 2: Application Code Structure ✓

### 2.1 Technology Choice

**Language**: Python 3.x
**Game Framework**: Pygame
**Database Driver**: pyodbc (ODBC Driver for SQL Server)

### 2.2 DatabaseManager Class

**File**: `database_manager.py`

**Connection String Formats**:

**Windows Authentication**:
```
DRIVER={ODBC Driver 17 for SQL Server};
SERVER=server_name;
DATABASE=database_name;
Trusted_Connection=yes;
```

**SQL Authentication**:
```
DRIVER={ODBC Driver 17 for SQL Server};
SERVER=server_name;
DATABASE=database_name;
UID=username;
PWD=password;
```

**Key Methods**:

1. `__init__(server, database, username=None, password=None, use_windows_auth=True)`
   - Initializes connection parameters
   - Builds connection string

2. `connect() -> bool`
   - Establishes connection to SQL Server
   - Returns True on success

3. `disconnect()`
   - Closes database connection

4. `execute_sp_InsertScore(player_name: str, score: int) -> bool`
   - Executes `sp_InsertScore` stored procedure
   - Returns True if successful

5. `execute_sp_GetTopScores(top_count: int = 10) -> List[Dict]`
   - Executes `sp_GetTopScores` stored procedure
   - Returns list of score dictionaries

6. `execute_sp_DeleteOldScores(days_old: int = 30) -> int`
   - Executes `sp_DeleteOldScores` stored procedure
   - Returns count of deleted records

### 2.3 Game Application

**File**: `snake_game.py`

**Features**:
- Classic Snake game mechanics
- Score tracking
- High score display (press 'H')
- Player name input on game over
- Database integration for persistent scores
- Graceful degradation if database unavailable

**Game Classes**:
- `Snake`: Manages snake body, movement, collision detection
- `Food`: Manages food placement and respawning
- `Game`: Main game loop, rendering, event handling, database integration

## Phase 3: Integration and Testing ✓

### 3.1 Function Calls in Application

#### On Application Start:
```python
db_manager = DatabaseManager(server, database, use_windows_auth=True)
db_manager.connect()
game = Game(db_manager)
game.load_high_scores()  # Calls execute_sp_GetTopScores(10)
```

#### On Game Over:
```python
# Player enters name via keyboard input
game.save_score(player_name, score)  # Calls execute_sp_InsertScore()
game.load_high_scores()  # Reloads top scores via execute_sp_GetTopScores(10)
```

#### View High Scores:
```python
# Press 'H' key
game.show_high_scores = True
# Displays results from execute_sp_GetTopScores(10)
```

#### Manual Cleanup (Optional):
```python
db_manager.execute_sp_DeleteOldScores(30)  # Delete scores older than 30 days
```

### 3.2 Expected Output

#### When New Score is Saved:

**Console Output**:
```
Successfully connected to SQL Server database: HighScoreGameDB
Score inserted successfully: PlayerName - 150
```

**Database State**:
- New record in `HighScores` table with:
  - PlayerName = "PlayerName"
  - Score = 150
  - DateAchieved = current timestamp
- If duplicate (same player, score, day): insertion prevented, error message shown

**Application State**:
- High scores list automatically refreshed
- New score appears in top 10 if high enough
- Game over screen shows updated rankings

#### When High Scores List is Loaded:

**Database Query Execution**:
```sql
EXEC sp_GetTopScores @TopCount = 10
```

**Stored Procedure Process**:
1. Opens FAST_FORWARD, READ_ONLY cursor
2. Fetches top 10 scores ordered by Score DESC
3. Assigns rank positions (1-10)
4. Formats dates
5. Returns result set

**Application Display**:
```
TOP 10 HIGH SCORES
1. Diana - 250 (2024-01-15 14:30:00)
2. Bob - 200 (2024-01-15 14:25:00)
3. Eve - 180 (2024-01-15 14:20:00)
...
```

**Console Output**:
```
Successfully connected to SQL Server database: HighScoreGameDB
```

### 3.3 Testing

**Test Script**: `test_database.py`

Run independently to test all database operations:
```bash
python test_database.py
```

**Test Coverage**:
1. Database connection
2. Insert multiple scores
3. Retrieve top scores
4. Duplicate prevention
5. Delete old scores
6. Final score retrieval

## File Structure

```
.
├── database/
│   ├── 00_SetupDatabase.sql          # Database creation
│   ├── 01_CreateTable.sql            # Table DDL
│   ├── 02_InsertScore_StoredProcedure.sql    # INSERT procedure
│   ├── 03_GetTopScores_StoredProcedure.sql   # SELECT procedure
│   ├── 04_DeleteOldScores_StoredProcedure.sql # DELETE procedure
│   └── 05_AllScripts.sql             # Combined setup script
├── database_manager.py               # DatabaseManager class
├── snake_game.py                     # Main game application
├── test_database.py                  # Database testing script
├── requirements.txt                  # Python dependencies
├── README.md                         # Setup and usage guide
└── IMPLEMENTATION_SUMMARY.md         # This file
```

## Quick Start

1. **Setup Database**:
   - Open SSMS
   - Execute `database/05_AllScripts.sql`

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Connection**:
   - Edit `snake_game.py` main() function
   - Update SERVER and DATABASE variables

4. **Run Game**:
   ```bash
   python snake_game.py
   ```

## Key Implementation Details

### Cursor Usage Justification

All stored procedures use cursors as required, even though simpler SQL would be more efficient:

1. **INSERT Cursor**: Validates duplicates before insertion
2. **SELECT Cursor**: Processes and ranks scores with custom logic
3. **DELETE Cursor**: Provides audit trail and logging capability

### Error Handling

- Database connection failures: Game continues without high scores
- Stored procedure errors: Caught and logged, operations fail gracefully
- Input validation: Both in application and stored procedures

### Performance Considerations

- Indexes on Score and DateAchieved for query performance
- FAST_FORWARD cursor for optimal read-only operations
- Temporary tables for result building in SELECT procedure

## Compliance with Requirements

✓ All database interactions use SQL Server CURSORS within stored procedures
✓ INSERT procedure uses cursor with justification comments
✓ SELECT procedure uses FAST_FORWARD, READ_ONLY cursor
✓ DELETE procedure uses UPDATABLE cursor
✓ Complete Python/Pygame application
✓ DatabaseManager class with connection string documentation
✓ Integration examples and expected output documented
✓ Comprehensive README and setup instructions

