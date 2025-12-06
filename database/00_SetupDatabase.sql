-- =============================================
-- Master Database Setup Script
-- Run this script to set up the entire database
-- =============================================
-- This script creates the database and executes all necessary
-- stored procedures for the High-Score Arcade Game application.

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

-- Run all table and stored procedure creation scripts
-- Note: Execute each script in order:
-- 1. 01_CreateTable.sql
-- 2. 02_InsertScore_StoredProcedure.sql
-- 3. 03_GetTopScores_StoredProcedure.sql
-- 4. 04_DeleteOldScores_StoredProcedure.sql

PRINT 'Please execute the following scripts in order:';
PRINT '1. 01_CreateTable.sql';
PRINT '2. 02_InsertScore_StoredProcedure.sql';
PRINT '3. 03_GetTopScores_StoredProcedure.sql';
PRINT '4. 04_DeleteOldScores_StoredProcedure.sql';
GO

