-- =============================================
-- Phase 1: Database Design - DML
-- Stored Procedure: DeleteOldScores (Using UPDATABLE CURSOR)
-- =============================================
-- Purpose: Delete all scores older than 30 days from the HighScores table
-- Note: This procedure uses an UPDATABLE cursor to demonstrate cursor-based
--       deletion. While a simple DELETE statement would be more efficient,
--       the cursor approach allows for logging, auditing, or conditional
--       deletion logic per record.

IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_DeleteOldScores]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_DeleteOldScores];
GO

CREATE PROCEDURE [dbo].[sp_DeleteOldScores]
    @DaysOld INT = 30
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Validate input parameter
    IF @DaysOld IS NULL OR @DaysOld < 0
    BEGIN
        SET @DaysOld = 30;
    END
    
    -- Declare variables for cursor operations
    DECLARE @Id INT;
    DECLARE @PlayerName NVARCHAR(100);
    DECLARE @Score INT;
    DECLARE @DateAchieved DATETIME2;
    DECLARE @DeletedCount INT = 0;
    DECLARE @CutoffDate DATETIME2 = DATEADD(DAY, -@DaysOld, GETDATE());
    
    -- CURSOR JUSTIFICATION:
    -- Using an UPDATABLE cursor allows us to:
    -- 1. Log each deleted record before deletion (audit trail)
    -- 2. Implement conditional deletion logic (e.g., keep top scores even if old)
    -- 3. Send notifications or trigger events for each deleted record
    -- 4. Perform complex business logic checks before deletion
    
    -- Declare UPDATABLE cursor for records older than the cutoff date
    DECLARE old_scores_cursor CURSOR FOR
        SELECT Id, PlayerName, Score, DateAchieved
        FROM [dbo].[HighScores]
        WHERE DateAchieved < @CutoffDate
        FOR UPDATE;
    
    OPEN old_scores_cursor;
    
    -- Fetch and process each old record
    FETCH NEXT FROM old_scores_cursor INTO @Id, @PlayerName, @Score, @DateAchieved;
    
    WHILE @@FETCH_STATUS = 0
    BEGIN
        -- Optional: Log the record being deleted (could insert into audit table)
        -- For demonstration, we'll just print the information
        PRINT 'Deleting old score: ID=' + CAST(@Id AS NVARCHAR(10)) + 
              ', Player=' + @PlayerName + 
              ', Score=' + CAST(@Score AS NVARCHAR(10)) + 
              ', Date=' + FORMAT(@DateAchieved, 'yyyy-MM-dd');
        
        -- Delete the current record using the cursor
        DELETE FROM [dbo].[HighScores]
        WHERE CURRENT OF old_scores_cursor;
        
        SET @DeletedCount = @DeletedCount + 1;
        
        -- Fetch next record
        FETCH NEXT FROM old_scores_cursor INTO @Id, @PlayerName, @Score, @DateAchieved;
    END
    
    -- Close and deallocate cursor
    CLOSE old_scores_cursor;
    DEALLOCATE old_scores_cursor;
    
    -- Return the count of deleted records
    SELECT @DeletedCount AS DeletedRecordsCount;
    
    PRINT 'Deleted ' + CAST(@DeletedCount AS NVARCHAR(10)) + ' old score record(s).';
    
    SET NOCOUNT OFF;
END
GO

PRINT 'Stored procedure sp_DeleteOldScores created successfully.';
GO

