-- =============================================
-- Phase 1: Database Design - DML
-- Stored Procedure: GetTopScores (Using FAST_FORWARD, READ_ONLY CURSOR)
-- =============================================
-- Purpose: Retrieve the top 10 high scores from the HighScores table
-- Note: This procedure uses a FAST_FORWARD, READ_ONLY cursor to demonstrate
--       cursor usage. FAST_FORWARD is optimized for forward-only, read-only
--       operations and provides the best performance for this type of cursor.

IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_GetTopScores]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_GetTopScores];
GO

CREATE PROCEDURE [dbo].[sp_GetTopScores]
    @TopCount INT = 10
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Validate input parameter
    IF @TopCount IS NULL OR @TopCount <= 0
    BEGIN
        SET @TopCount = 10;
    END
    
    -- Declare variables for cursor operations
    DECLARE @PlayerName NVARCHAR(100);
    DECLARE @Score INT;
    DECLARE @DateAchieved DATETIME2;
    DECLARE @ResultCount INT = 0;
    
    -- Create a temporary table to store results
    CREATE TABLE #TopScores (
        PlayerName NVARCHAR(100),
        Score INT,
        DateAchieved DATETIME2,
        RankPosition INT
    );
    
    -- CURSOR JUSTIFICATION:
    -- Using a FAST_FORWARD, READ_ONLY cursor allows us to:
    -- 1. Process scores one at a time for potential formatting or transformation
    -- 2. Add ranking logic or additional calculations per record
    -- 3. Implement pagination or filtering logic during iteration
    -- 4. Build a result set with custom ordering or grouping
    
    -- Declare FAST_FORWARD, READ_ONLY cursor for optimal forward-only reading
    DECLARE top_scores_cursor CURSOR FAST_FORWARD READ_ONLY FOR
        SELECT TOP (@TopCount)
            PlayerName,
            Score,
            DateAchieved
        FROM [dbo].[HighScores]
        ORDER BY Score DESC, DateAchieved DESC;
    
    OPEN top_scores_cursor;
    
    -- Fetch and process each record
    FETCH NEXT FROM top_scores_cursor INTO @PlayerName, @Score, @DateAchieved;
    
    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @ResultCount = @ResultCount + 1;
        
        -- Insert into temporary table with rank position
        INSERT INTO #TopScores (PlayerName, Score, DateAchieved, RankPosition)
        VALUES (@PlayerName, @Score, @DateAchieved, @ResultCount);
        
        -- Fetch next record
        FETCH NEXT FROM top_scores_cursor INTO @PlayerName, @Score, @DateAchieved;
    END
    
    -- Close and deallocate cursor
    CLOSE top_scores_cursor;
    DEALLOCATE top_scores_cursor;
    
    -- Return the results
    SELECT 
        RankPosition,
        PlayerName,
        Score,
        DateAchieved,
        FORMAT(DateAchieved, 'yyyy-MM-dd HH:mm:ss') AS FormattedDate
    FROM #TopScores
    ORDER BY RankPosition;
    
    -- Clean up temporary table
    DROP TABLE #TopScores;
    
    SET NOCOUNT OFF;
END
GO

PRINT 'Stored procedure sp_GetTopScores created successfully.';
GO

