-- =============================================
-- Complete Database Setup Script
-- This script combines all database setup scripts into one file
-- Execute this script to set up everything at once
-- =============================================

-- Create database if it doesn't exist
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'HighScoreGameDB')
BEGIN
    CREATE DATABASE [HighScoreGameDB];
    PRINT 'Database HighScoreGameDB created successfully.';
END
ELSE
BEGIN
    PRINT 'Database HighScoreGameDB already exists.';
END
GO

-- Use the database
USE [HighScoreGameDB];
GO

-- =============================================
-- Create HighScores Table
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[HighScores]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[HighScores] (
        [Id] INT IDENTITY(1,1) PRIMARY KEY,
        [PlayerName] NVARCHAR(100) NOT NULL,
        [Score] INT NOT NULL,
        [DateAchieved] DATETIME2 NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [CK_Score_Positive] CHECK ([Score] >= 0)
    );
    
    CREATE INDEX [IX_HighScores_Score] ON [dbo].[HighScores] ([Score] DESC);
    CREATE INDEX [IX_HighScores_DateAchieved] ON [dbo].[HighScores] ([DateAchieved]);
    
    PRINT 'HighScores table created successfully.';
END
ELSE
BEGIN
    PRINT 'HighScores table already exists.';
END
GO

-- =============================================
-- Create sp_InsertScore Stored Procedure
-- =============================================
IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_InsertScore]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_InsertScore];
GO

CREATE PROCEDURE [dbo].[sp_InsertScore]
    @PlayerName NVARCHAR(100),
    @Score INT
AS
BEGIN
    SET NOCOUNT ON;
    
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
    
    DECLARE @ExistingScore INT;
    DECLARE @CurrentDate DATETIME2 = GETDATE();
    
    DECLARE score_check_cursor CURSOR FOR
        SELECT Score
        FROM [dbo].[HighScores]
        WHERE PlayerName = @PlayerName
          AND Score = @Score
          AND CAST(DateAchieved AS DATE) = CAST(@CurrentDate AS DATE);
    
    OPEN score_check_cursor;
    FETCH NEXT FROM score_check_cursor INTO @ExistingScore;
    
    IF @@FETCH_STATUS <> 0
    BEGIN
        CLOSE score_check_cursor;
        DEALLOCATE score_check_cursor;
        
        INSERT INTO [dbo].[HighScores] (PlayerName, Score, DateAchieved)
        VALUES (@PlayerName, @Score, @CurrentDate);
        
        PRINT 'Score inserted successfully: ' + @PlayerName + ' - ' + CAST(@Score AS NVARCHAR(10));
    END
    ELSE
    BEGIN
        CLOSE score_check_cursor;
        DEALLOCATE score_check_cursor;
        
        PRINT 'Duplicate score detected. Score not inserted.';
        RAISERROR('A score with the same value for this player was already recorded today.', 10, 1);
    END
    
    SET NOCOUNT OFF;
END
GO

-- =============================================
-- Create sp_GetTopScores Stored Procedure
-- =============================================
IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_GetTopScores]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_GetTopScores];
GO

CREATE PROCEDURE [dbo].[sp_GetTopScores]
    @TopCount INT = 10
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @TopCount IS NULL OR @TopCount <= 0
    BEGIN
        SET @TopCount = 10;
    END
    
    DECLARE @PlayerName NVARCHAR(100);
    DECLARE @Score INT;
    DECLARE @DateAchieved DATETIME2;
    DECLARE @ResultCount INT = 0;
    
    CREATE TABLE #TopScores (
        PlayerName NVARCHAR(100),
        Score INT,
        DateAchieved DATETIME2,
        RankPosition INT
    );
    
    DECLARE top_scores_cursor CURSOR FAST_FORWARD READ_ONLY FOR
        SELECT TOP (@TopCount)
            PlayerName,
            Score,
            DateAchieved
        FROM [dbo].[HighScores]
        ORDER BY Score DESC, DateAchieved DESC;
    
    OPEN top_scores_cursor;
    FETCH NEXT FROM top_scores_cursor INTO @PlayerName, @Score, @DateAchieved;
    
    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @ResultCount = @ResultCount + 1;
        
        INSERT INTO #TopScores (PlayerName, Score, DateAchieved, RankPosition)
        VALUES (@PlayerName, @Score, @DateAchieved, @ResultCount);
        
        FETCH NEXT FROM top_scores_cursor INTO @PlayerName, @Score, @DateAchieved;
    END
    
    CLOSE top_scores_cursor;
    DEALLOCATE top_scores_cursor;
    
    SELECT 
        RankPosition,
        PlayerName,
        Score,
        DateAchieved,
        FORMAT(DateAchieved, 'yyyy-MM-dd HH:mm:ss') AS FormattedDate
    FROM #TopScores
    ORDER BY RankPosition;
    
    DROP TABLE #TopScores;
    
    SET NOCOUNT OFF;
END
GO

-- =============================================
-- Create sp_DeleteOldScores Stored Procedure
-- =============================================
IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[sp_DeleteOldScores]') AND type in (N'P', N'PC'))
    DROP PROCEDURE [dbo].[sp_DeleteOldScores];
GO

CREATE PROCEDURE [dbo].[sp_DeleteOldScores]
    @DaysOld INT = 30
AS
BEGIN
    SET NOCOUNT ON;
    
    IF @DaysOld IS NULL OR @DaysOld < 0
    BEGIN
        SET @DaysOld = 30;
    END
    
    DECLARE @Id INT;
    DECLARE @PlayerName NVARCHAR(100);
    DECLARE @Score INT;
    DECLARE @DateAchieved DATETIME2;
    DECLARE @DeletedCount INT = 0;
    DECLARE @CutoffDate DATETIME2 = DATEADD(DAY, -@DaysOld, GETDATE());
    
    DECLARE old_scores_cursor CURSOR FOR
        SELECT Id, PlayerName, Score, DateAchieved
        FROM [dbo].[HighScores]
        WHERE DateAchieved < @CutoffDate
        FOR UPDATE;
    
    OPEN old_scores_cursor;
    FETCH NEXT FROM old_scores_cursor INTO @Id, @PlayerName, @Score, @DateAchieved;
    
    WHILE @@FETCH_STATUS = 0
    BEGIN
        PRINT 'Deleting old score: ID=' + CAST(@Id AS NVARCHAR(10)) + 
              ', Player=' + @PlayerName + 
              ', Score=' + CAST(@Score AS NVARCHAR(10)) + 
              ', Date=' + FORMAT(@DateAchieved, 'yyyy-MM-dd');
        
        DELETE FROM [dbo].[HighScores]
        WHERE CURRENT OF old_scores_cursor;
        
        SET @DeletedCount = @DeletedCount + 1;
        
        FETCH NEXT FROM old_scores_cursor INTO @Id, @PlayerName, @Score, @DateAchieved;
    END
    
    CLOSE old_scores_cursor;
    DEALLOCATE old_scores_cursor;
    
    SELECT @DeletedCount AS DeletedRecordsCount;
    
    PRINT 'Deleted ' + CAST(@DeletedCount AS NVARCHAR(10)) + ' old score record(s).';
    
    SET NOCOUNT OFF;
END
GO

PRINT 'All database objects created successfully!';
PRINT 'Database setup complete.';
GO

