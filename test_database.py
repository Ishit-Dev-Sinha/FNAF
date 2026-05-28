#!/usr/bin/env python3
"""
Test script to verify database functionality for FNAF game
"""
from models import DatabaseManager

def test_database():
    """Test basic database operations"""
    try:
        # Initialize database manager
        db = DatabaseManager()
        print("✓ Database connection established")
        
        # Test player creation
        player = db.get_or_create_player("TestPlayer")
        print(f"✓ Player created: {player.player_name}")
        
        # Test session creation
        session_id = db.start_game_session("TestPlayer", 1, 4)
        print(f"✓ Game session started: {session_id}")
        
        # Test session completion
        success = db.end_game_session(
            session_id,
            completed=True,
            power_remaining=75.5,
            freddy_encounters=3,
            camera_uses=15,
            door_uses=8,
            light_uses=12
        )
        print(f"✓ Game session completed: {success}")
        
        # Test statistics retrieval
        stats = db.get_player_stats("TestPlayer")
        if stats:
            print(f"✓ Player stats retrieved:")
            print(f"  - Total games: {stats.total_games}")
            print(f"  - Total wins: {stats.total_wins}")
            print(f"  - Win rate: {stats.win_rate:.1f}%")
            print(f"  - Highest night: {stats.highest_night}")
            print(f"  - Best power efficiency: {stats.best_power_efficiency}")
        
        # Test leaderboard
        leaderboard = db.get_leaderboard(5)
        print(f"✓ Leaderboard retrieved: {len(leaderboard)} players")
        
        # Test recent games
        recent = db.get_recent_games(limit=5)
        print(f"✓ Recent games retrieved: {len(recent)} games")
        
        print("\n🎉 All database tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

if __name__ == "__main__":
    test_database()