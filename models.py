
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class Player(Base):
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Statistics
    total_games = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    highest_night = Column(Integer, default=1)
    total_playtime = Column(Float, default=0.0)
    
    def __repr__(self):
        return f"<Player(name='{self.name}', wins={self.wins}, losses={self.losses})>"

class GameSession(Base):
    __tablename__ = 'game_sessions'
    
    id = Column(Integer, primary_key=True)
    player_name = Column(String(255), nullable=False)
    night = Column(Integer, nullable=False)
    difficulty = Column(Integer, nullable=False)
    completed = Column(Boolean, default=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    duration = Column(Float)  # In seconds
    
    # Game stats
    power_remaining = Column(Float, default=0.0)
    freddy_encounters = Column(Integer, default=0)
    camera_uses = Column(Integer, default=0)
    door_uses = Column(Integer, default=0)
    light_uses = Column(Integer, default=0)
    cause_of_death = Column(String(255))
    
    def __repr__(self):
        return f"<GameSession(player='{self.player_name}', night={self.night}, completed={self.completed})>"

class DatabaseManager:
    def __init__(self, database_url=None):
        if database_url is None:
            database_url = os.getenv('DATABASE_URL', 'sqlite:///fnaf_game.db')
        
        # Handle PostgreSQL URL format for Replit
        if database_url.startswith('postgresql://'):
            database_url = database_url.replace('postgresql://', 'postgresql+psycopg2://', 1)
        
        self.engine = create_engine(database_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        return self.Session()
    
    def get_or_create_player(self, name):
        session = self.get_session()
        try:
            player = session.query(Player).filter_by(name=name).first()
            if not player:
                player = Player(name=name)
                session.add(player)
                session.commit()
            return player
        finally:
            session.close()
    
    def start_game_session(self, player_name, night, difficulty):
        session = self.get_session()
        try:
            game_session = GameSession(
                player_name=player_name,
                night=night,
                difficulty=difficulty
            )
            session.add(game_session)
            session.commit()
            return game_session.id
        finally:
            session.close()
    
    def end_game_session(self, session_id, completed=False, power_remaining=0.0,
                        freddy_encounters=0, camera_uses=0, door_uses=0,
                        light_uses=0, cause_of_death=None):
        session = self.get_session()
        try:
            game_session = session.query(GameSession).filter_by(id=session_id).first()
            if game_session:
                game_session.completed = completed
                game_session.end_time = datetime.utcnow()
                game_session.duration = (game_session.end_time - game_session.start_time).total_seconds()
                game_session.power_remaining = power_remaining
                game_session.freddy_encounters = freddy_encounters
                game_session.camera_uses = camera_uses
                game_session.door_uses = door_uses
                game_session.light_uses = light_uses
                game_session.cause_of_death = cause_of_death
                
                # Update player stats
                player = self.get_or_create_player(game_session.player_name)
                player.total_games += 1
                player.total_playtime += game_session.duration
                
                if completed:
                    player.wins += 1
                    player.highest_night = max(player.highest_night, game_session.night)
                else:
                    player.losses += 1
                
                session.commit()
        finally:
            session.close()
    
    def get_player_stats(self, player_name):
        session = self.get_session()
        try:
            player = session.query(Player).filter_by(name=player_name).first()
            if player:
                return {
                    'name': player.name,
                    'total_games': player.total_games,
                    'wins': player.wins,
                    'losses': player.losses,
                    'win_rate': player.wins / max(player.total_games, 1) * 100,
                    'highest_night': player.highest_night,
                    'total_playtime': player.total_playtime
                }
            return None
        finally:
            session.close()
    
    def get_leaderboard(self, limit=10):
        session = self.get_session()
        try:
            return session.query(Player).order_by(Player.highest_night.desc(), Player.wins.desc()).limit(limit).all()
        finally:
            session.close()
    
    def get_recent_sessions(self, player_name=None, limit=10):
        session = self.get_session()
        try:
            query = session.query(GameSession).order_by(GameSession.start_time.desc())
            if player_name:
                query = query.filter_by(player_name=player_name)
            return query.limit(limit).all()
        finally:
            session.close()
