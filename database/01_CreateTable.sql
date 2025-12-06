-- =============================================
-- Phase 1: Database Design - DDL
-- High-Score Arcade Game Database Schema
-- =============================================

-- Create the HighScores table
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[HighScores]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[HighScores] (
        [Id] INT IDENTITY(1,1) PRIMARY KEY,
        [PlayerName] NVARCHAR(100) NOT NULL,
        [Score] INT NOT NULL,
        [DateAchieved] DATETIME2 NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [CK_Score_Positive] CHECK ([Score] >= 0)
    );
    
    -- Create index on Score for better performance when retrieving top scores
    CREATE INDEX [IX_HighScores_Score] ON [dbo].[HighScores] ([Score] DESC);
    
    -- Create index on DateAchieved for efficient date-based queries
    CREATE INDEX [IX_HighScores_DateAchieved] ON [dbo].[HighScores] ([DateAchieved]);
    
    PRINT 'HighScores table created successfully.';
END
ELSE
BEGIN
    PRINT 'HighScores table already exists.';
END
GO

