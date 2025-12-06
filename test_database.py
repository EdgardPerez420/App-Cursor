"""
Test script to demonstrate database stored procedure calls.
This script can be run independently to test the database integration.
"""

from database_manager import DatabaseManager


def test_database_operations():
    """Test all database operations."""
    
    # Database configuration - UPDATE THESE VALUES
    SERVER = "localhost"  # or "localhost\\SQLEXPRESS"
    DATABASE = "HighScoreGameDB"
    USE_WINDOWS_AUTH = True
    
    print("=" * 60)
    print("Database Operations Test")
    print("=" * 60)
    
    # Initialize database manager
    if USE_WINDOWS_AUTH:
        db_manager = DatabaseManager(
            server=SERVER,
            database=DATABASE,
            use_windows_auth=True
        )
    else:
        # Uncomment and set if using SQL Authentication
        # db_manager = DatabaseManager(
        #     server=SERVER,
        #     database=DATABASE,
        #     username="your_username",
        #     password="your_password",
        #     use_windows_auth=False
        # )
        print("Please configure SQL Authentication in the script.")
        return
    
    # Test 1: Connect to database
    print("\n[Test 1] Connecting to database...")
    if not db_manager.connect():
        print("ERROR: Failed to connect to database.")
        print("Please verify:")
        print("  1. SQL Server is running")
        print("  2. Database 'HighScoreGameDB' exists")
        print("  3. Connection parameters are correct")
        return
    print("✓ Connected successfully")
    
    # Test 2: Insert scores
    print("\n[Test 2] Inserting test scores...")
    test_scores = [
        ("Alice", 150),
        ("Bob", 200),
        ("Charlie", 100),
        ("Diana", 250),
        ("Eve", 180),
    ]
    
    for player, score in test_scores:
        success = db_manager.execute_sp_InsertScore(player, score)
        if success:
            print(f"  ✓ Inserted: {player} - {score}")
        else:
            print(f"  ✗ Failed to insert: {player} - {score}")
    
    # Test 3: Get top scores
    print("\n[Test 3] Retrieving top 10 scores...")
    top_scores = db_manager.execute_sp_GetTopScores(10)
    
    if top_scores:
        print("  Top Scores:")
        for score_data in top_scores:
            rank = score_data.get('RankPosition', 'N/A')
            player = score_data.get('PlayerName', 'Unknown')
            score = score_data.get('Score', 0)
            date_str = score_data.get('FormattedDate', 'N/A')
            print(f"    {rank}. {player} - {score} ({date_str})")
    else:
        print("  No scores found.")
    
    # Test 4: Try to insert duplicate (should fail)
    print("\n[Test 4] Testing duplicate score prevention...")
    # Try to insert same score for same player (if run on same day)
    result = db_manager.execute_sp_InsertScore("Alice", 150)
    if not result:
        print("  ✓ Duplicate prevention working (expected behavior)")
    else:
        print("  Note: Duplicate was inserted (may be different day)")
    
    # Test 5: Delete old scores (optional - comment out if you want to keep test data)
    print("\n[Test 5] Testing delete old scores (older than 365 days)...")
    deleted = db_manager.execute_sp_DeleteOldScores(365)  # Only very old scores
    print(f"  Deleted {deleted} old score(s)")
    
    # Test 6: Get top scores again
    print("\n[Test 6] Final top scores list...")
    top_scores = db_manager.execute_sp_GetTopScores(10)
    if top_scores:
        print("  Top Scores:")
        for score_data in top_scores:
            rank = score_data.get('RankPosition', 'N/A')
            player = score_data.get('PlayerName', 'Unknown')
            score = score_data.get('Score', 0)
            print(f"    {rank}. {player} - {score}")
    
    # Cleanup
    print("\n[Cleanup] Disconnecting from database...")
    db_manager.disconnect()
    print("✓ Disconnected")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_database_operations()

