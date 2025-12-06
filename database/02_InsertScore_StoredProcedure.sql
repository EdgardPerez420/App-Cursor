-- =============================================
-- Phase 1: Database Design - DML
-- Stored Procedure: InsertScore (Using CURSOR)
-- =============================================
-- Purpose: Insert a new high score into the HighScores table
-- Note: This procedure uses a CURSOR to demonstrate cursor usage,
--       even though a simple INSERT would be more efficient.
--       The cursor approach allows for potential future enhancements
--       such as checking for duplicate entries, validating against
--       existing scores, or implementing complex business logic.

IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_InsertScore]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_InsertScore];
GO

CREATE PROCEDURE [dbo].[sp_InsertScore]
    @PlayerName NVARCHAR(100),
    @Score INT
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Validate input parameters
    IF @PlayerName IS NULL OR LEN(LTRIM(RTRIM(@PlayerName))) = 0
    BEGIN
        RAISERROR('PlayerName cannot be null or empty.', 16, 1);
        RETURN;
    END
    
    IF @Score IS NULL OR @Score < 0
    BEGIN
        RAISERROR('Score must be a non-negative integer.', 16, 1);
        RETURN;
    END
    
    -- Declare variables for cursor operations
    DECLARE @ExistingScore INT;
    DECLARE @RecordCount INT;
    DECLARE @CurrentDate DATETIME2 = GETDATE();
    
    -- CURSOR JUSTIFICATION:
    -- While a simple INSERT would suffice, using a cursor allows us to:
    -- 1. Check if this is a duplicate entry (same player, same score, same day)
    -- 2. Implement business logic such as "only top 100 scores are kept"
    -- 3. Add audit logging or trigger additional processes
    -- 4. Validate against existing records before insertion
    
    -- Declare and open cursor to check for existing similar scores
    DECLARE score_check_cursor CURSOR FOR
        SELECT Score
        FROM [dbo].[HighScores]
        WHERE PlayerName = @PlayerName
          AND Score = @Score
          AND CAST(DateAchieved AS DATE) = CAST(@CurrentDate AS DATE);
    
    OPEN score_check_cursor;
    
    -- Fetch the first (and potentially only) matching record
    FETCH NEXT FROM score_check_cursor INTO @ExistingScore;
    
    -- If no duplicate found, proceed with insertion
    IF @@FETCH_STATUS <> 0
    BEGIN
        -- Close and deallocate the cursor before inserting
        CLOSE score_check_cursor;
        DEALLOCATE score_check_cursor;
        
        -- Insert the new score
        INSERT INTO [dbo].[HighScores] (PlayerName, Score, DateAchieved)
        VALUES (@PlayerName, @Score, @CurrentDate);
        
        PRINT 'Score inserted successfully: ' + @PlayerName + ' - ' + CAST(@Score AS NVARCHAR(10));
    END
    ELSE
    BEGIN
        -- Duplicate found, close cursor and return without inserting
        CLOSE score_check_cursor;
        DEALLOCATE score_check_cursor;
        
        PRINT 'Duplicate score detected. Score not inserted.';
        RAISERROR('A score with the same value for this player was already recorded today.', 10, 1);
    END
    
    SET NOCOUNT OFF;
END
GO

PRINT 'Stored procedure sp_InsertScore created successfully.';
GO

