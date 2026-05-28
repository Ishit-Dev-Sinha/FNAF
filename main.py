import pygame
import random
import math
import time
import json
import os
from enum import Enum
from typing import Dict, List, Tuple, Optional
from models import DatabaseManager
from gesture_control import HandGestureController
import os
import sys
#import mediapipe as mp
#print(mp.__file__)

def resource_path(relative_path):
    """ Get absolute path to resource for PyInstaller or normal run """
    base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base_path, relative_path)

# Initialize Pygame
pygame.init()

# Initialize audio with fallback for headless environments
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    audio_enabled = True
except pygame.error:
    # Fallback for environments without audio support
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    pygame.mixer.quit()
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        audio_enabled = True
    except pygame.error:
        print("Audio initialization failed - running in silent mode")
        audio_enabled = False

# Constants
WINDOW_WIDTH, WINDOW_HEIGHT = 1000, 600
FPS = 60
GAME_TITLE = "Five Nights at Freddy's - Enhanced Edition"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
ORANGE = (255, 165, 0)
GOLD = (254, 255, 0)


# Game States
class GameState(Enum):
    MAIN_MENU = 1
    OPTIONS = 2
    PLAYING = 3
    GAME_OVER = 4
    WIN = 5
    PAUSED = 6
    NIGHT_SELECT = 7
    CUSTOM_NIGHT = 8


class FreddyState(Enum):
    WAITING = 1
    MOVING = 2
    STALKING = 3
    ATTACKING = 4


# Initialize display with fallback for headless environments
try:
    # Try to create display normally
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(GAME_TITLE)
    display_enabled = True
except pygame.error:
    # Fallback for headless environments
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(GAME_TITLE)
    display_enabled = True
    print("Running in headless mode")

clock = pygame.time.Clock()


class AssetManager:
    """Manages all game assets - sounds, images, and procedural generation"""

    def __init__(self):
        self.sounds = {}
        self.images = {}
        self.fonts = {}
        self.camera_backgrounds = {}
        self.freddy_sprites = {}
        self.ui_elements = {}
        self.door_frames = {}
        self.light_overlays = {}
        self.load_assets()

    def load_assets(self):
        """Load all game assets"""
        # Load fonts
        self.fonts['title'] = pygame.font.Font(None, 72)
        self.fonts['large'] = pygame.font.Font(None, 48)
        self.fonts['medium'] = pygame.font.Font(None, 36)
        self.fonts['small'] = pygame.font.Font(None, 24)
        self.fonts['tiny'] = pygame.font.Font(None, 18)

        # Load external audio files
        self.load_external_audio()

        # Generate procedural sounds
        self.generate_sounds()

        # Load external images
        self.load_images()

        # Generate any remaining procedural elements
        self.generate_fallback_images()

    def generate_sounds(self):
        """Generate procedural sound effects"""
        if not audio_enabled:
            return

        try:
            import numpy as np
            sample_rate = 22050

            # Door slam sound
            duration = 0.3
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            door_sound = np.random.uniform(-0.5, 0.5, samples) * np.exp(
                -t * 8) * 32767
            door_stereo = np.column_stack(
                (door_sound, door_sound)).astype(np.int16)
            self.sounds['door_slam'] = pygame.sndarray.make_sound(door_stereo)

            # Light switch sound
            duration = 0.1
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            light_sound = np.random.uniform(-0.15, 0.15, samples) * np.exp(
                -t * 20) * 32767
            light_stereo = np.column_stack(
                (light_sound, light_sound)).astype(np.int16)
            self.sounds['light_switch'] = pygame.sndarray.make_sound(
                light_stereo)

            # Camera sound
            duration = 0.2
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            freq = 800 + t * 200
            camera_sound = 0.3 * np.sin(t * freq * 2 * np.pi) * np.exp(
                -t * 5) * 32767
            camera_stereo = np.column_stack(
                (camera_sound, camera_sound)).astype(np.int16)
            self.sounds['camera'] = pygame.sndarray.make_sound(camera_stereo)

            # Footsteps sound
            duration = 1.5
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            step_cycle = ((t * 3) % 1)
            step_mask = step_cycle < 0.1
            footstep_sound = np.random.uniform(-0.2, 0.2, samples) * np.exp(
                -step_cycle * 10) * step_mask * 32767
            footstep_stereo = np.column_stack(
                (footstep_sound, footstep_sound)).astype(np.int16)
            self.sounds['footsteps'] = pygame.sndarray.make_sound(
                footstep_stereo)

            # Breathing sound
            duration = 2.0
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            breath_cycle = np.sin(t * np.pi * 0.6)
            breathing_sound = np.random.uniform(-0.075, 0.075,
                                                samples) * breath_cycle * 32767
            breathing_stereo = np.column_stack(
                (breathing_sound, breathing_sound)).astype(np.int16)
            self.sounds['breathing'] = pygame.sndarray.make_sound(
                breathing_stereo)

            # Jumpscare sound
            duration = 1.0
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples, False)
            jumpscare_sound = 0.8 * np.random.uniform(-1, 1, samples) * np.sin(
                t * 200 * np.pi) * 32767
            jumpscare_stereo = np.column_stack(
                (jumpscare_sound, jumpscare_sound)).astype(np.int16)
            self.sounds['jumpscare'] = pygame.sndarray.make_sound(
                jumpscare_stereo)

            # Set volumes
            for sound in self.sounds.values():
                sound.set_volume(0.5)

        except ImportError:
            print("NumPy not available - running without sound effects")

    def load_external_audio(self):
        """Load external audio files"""
        if not audio_enabled:
            return

        audio_files = {
            'breathing': resource_path(os.path.join('assets', 'audio', 'breathing.mp3')),
            'fnaf_static': resource_path(os.path.join('assets', 'audio', 'fnaf_static.wav')),
            'footsteps_file': resource_path(os.path.join('assets', 'audio', 'footsteps.wav')),
            'jumpscare_file': resource_path(os.path.join('assets', 'audio', 'jumpscare.mp3'))
        }

        for sound_name, file_path in audio_files.items():
            try:
                sound = pygame.mixer.Sound(file_path)
                self.sounds[sound_name] = sound
                print(f"Loaded external audio: {sound_name}")
            except (pygame.error, FileNotFoundError) as e:
                print(f"Could not load {file_path}: {e}")

        # Set initial volumes
        if 'breathing' in self.sounds:
            self.sounds['breathing'].set_volume(0.8)  # Set to audible level
            print("Set breathing volume to 0.8")
        if 'fnaf_static' in self.sounds:
            self.sounds['fnaf_static'].set_volume(0.8)
        if 'footsteps_file' in self.sounds:
            self.sounds['footsteps_file'].set_volume(0.6)
        if 'jumpscare_file' in self.sounds:
            self.sounds['jumpscare_file'].set_volume(1.0)

    def load_images(self):
        """Load external image assets"""
        try:
            # Load office background variants
            office_variants = [
                'office_main',
                'office_main_left_door',
                'office_main_right_door', 
                'office_main_both_doors',
                'office_left_light',
                'office_right_light',
                'office_left_freddy',
                'office_right_freddy',
                'office_glitch'
            ]

            for variant in office_variants:
                try:
                    path = resource_path(os.path.join('assets', 'office', f'{variant}.png'))
                    if variant == 'office_glitch':
                        self.images[variant] = pygame.image.load(path).convert_alpha()
                    else:
                        self.images[variant] = pygame.image.load(path).convert()
                    print(f"Loaded {variant} successfully!")
                except pygame.error as e:
                    print(f"Could not load {variant}: {e}")

            # Set default office background
            if 'office_main' in self.images:
                self.images['office'] = self.images['office_main']

            # Load camera backgrounds and assign to camera keys
            camera_mappings = {
                'stage': 'CAM1A',
                'dining_area': 'CAM1B',
                'pirates_cove': 'CAM1C',
                'west_hall': 'CAM2A',
                'west_hall_corner': 'CAM2B',
                'supply_closet': 'CAM3',
                'east_hall': 'CAM4A',
                'east_hall_corner': 'CAM4B',
                'backstage': 'CAM5',
                'kitchen': 'CAM6',
                'bathrooms': 'CAM7'
            }

            for location, cam_id in camera_mappings.items():
                try:
                    img_path = resource_path(os.path.join('assets', 'cameras', f'{location}.png'))
                    loaded_img = pygame.image.load(img_path).convert()
                    scaled_img = pygame.transform.scale(
                        loaded_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
                    self.images[f'camera_{cam_id}'] = scaled_img
                    self.camera_backgrounds[location] = loaded_img
                    print(f"Loaded camera image: {location} -> {cam_id}")
                except pygame.error as e:
                    print(f"Could not load camera image {img_path}: {e}")

            # Load Freddy sprites
            freddy_poses = ["waiting", "moving", "stage", "hallway", "door"]
            for pose in freddy_poses:
                try:
                    img_path = resource_path(os.path.join('assets', 'freddy', f'freddy_{pose}.png'))
                    self.freddy_sprites[pose] = pygame.image.load(img_path).convert_alpha()
                    print(f"Loaded Freddy sprite: {pose}")
                except pygame.error as e:
                    print(f"Could not load Freddy sprite {img_path}: {e}")

            # Load UI elements
            ui_elements = [
                "button_normal", "button_hover", "door_button", "light_button",
                "camera_button", "fnaf_cam"
            ]
            for element in ui_elements:
                try:
                    img_path = resource_path(os.path.join('assets', 'ui', f'{element}.png'))
                    self.ui_elements[element] = pygame.image.load(img_path).convert_alpha()
                    print(f"Loaded UI element: {element}")
                except pygame.error as e:
                    print(f"Could not load UI element {img_path}: {e}")

            print("External images loaded successfully!")
        except Exception as e:
            print(f"Error loading images: {e}")

    def generate_fallback_images(self):
        """Generate procedural images only for missing assets"""
        # Only generate office background if not loaded from file
        if 'office' not in self.images:
            office_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            office_surf.fill((20, 20, 20))

            # Draw office desk
            pygame.draw.rect(office_surf, (60, 40, 20), (400, 450, 400, 150))
            pygame.draw.rect(office_surf, (80, 60, 40), (420, 430, 360, 20))

            # Draw monitor
            pygame.draw.rect(office_surf, BLACK, (520, 380, 160, 100))
            pygame.draw.rect(office_surf, (0, 50, 0), (530, 390, 140, 70))

            # Draw door frames
            pygame.draw.polygon(office_surf, (60, 60, 60),
                                [(0, 0), (0, WINDOW_HEIGHT),
                                 (200, WINDOW_HEIGHT), (300, 450), (300, 150),
                                 (200, 0)])
            pygame.draw.polygon(office_surf, (60, 60, 60),
                                [(WINDOW_WIDTH, 0), (WINDOW_WIDTH - 200, 0),
                                 (WINDOW_WIDTH - 300, 150),
                                 (WINDOW_WIDTH - 300, 450),
                                 (WINDOW_WIDTH - 200, WINDOW_HEIGHT),
                                 (WINDOW_WIDTH, WINDOW_HEIGHT)])

            self.images['office'] = office_surf
            print("Generated fallback office background")

        # Generate camera backgrounds (with external asset support)
        self.generate_camera_backgrounds()

        # Generate missing Freddy sprites
        self.generate_missing_freddy_sprites()

        # Generate missing UI elements
        self.generate_missing_ui_elements()

        # Generate door animation frames
        self.generate_door_frames()

        # Generate light overlays
        self.generate_light_overlays()

    def generate_camera_backgrounds(self):
        """Generate camera view backgrounds (as fallback)"""
        camera_configs = {
            'CAM1A': {
                'name': 'Show Stage',
                'color': (40, 20, 10),
                'type': 'stage',
                'file': 'stage'
            },
            'CAM1B': {
                'name': 'Dining Area',
                'color': (20, 20, 40),
                'type': 'dining',
                'file': 'dining_area'
            },
            'CAM1C': {
                'name': 'Pirate Cove',
                'color': (40, 20, 20),
                'type': 'cove',
                'file': 'pirates_cove'
            },
            'CAM2A': {
                'name': 'West Hall',
                'color': (15, 20, 25),
                'type': 'hallway',
                'file': 'west_hall'
            },
            'CAM2B': {
                'name': 'West Hall Corner',
                'color': (10, 10, 10),
                'type': 'corner',
                'file': 'west_hall_corner'
            },
            'CAM3': {
                'name': 'Supply Closet',
                'color': (25, 25, 25),
                'type': 'closet',
                'file': 'supply_closet'
            },
            'CAM4A': {
                'name': 'East Hall',
                'color': (15, 20, 25),
                'type': 'hallway',
                'file': 'east_hall'
            },
            'CAM4B': {
                'name': 'East Hall Corner',
                'color': (10, 10, 10),
                'type': 'corner',
                'file': 'east_hall_corner'
            },
            'CAM5': {
                'name': 'Backstage',
                'color': (30, 15, 10),
                'type': 'backstage',
                'file': 'backstage'
            },
            'CAM6': {
                'name': 'Kitchen',
                'color': (25, 25, 25),
                'type': 'kitchen',
                'file': 'kitchen'
            },
            'CAM7': {
                'name': 'Restrooms',
                'color': (20, 25, 20),
                'type': 'restroom',
                'file': 'bathrooms'
            }
        }

        for cam_id, config in camera_configs.items():
            camera_key = f'camera_{cam_id}'

            # Skip if camera image already exists (loaded from file)
            if camera_key in self.images:
                continue

            # Try to use external image first
            file_key = config['file']
            if file_key in self.camera_backgrounds:
                # Scale external image to fit game window
                external_img = self.camera_backgrounds[file_key]
                surf = pygame.transform.scale(external_img,
                                              (WINDOW_WIDTH, WINDOW_HEIGHT))
                self.images[camera_key] = surf
                print(f"Used external image for {cam_id}")
            else:
                # Generate fallback only if external image not available
                surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
                surf.fill(config['color'])

                # Add some details based on type
                if config['type'] == 'stage':
                    # Draw stage
                    pygame.draw.rect(surf, (60, 40, 30), (300, 200, 200, 300))
                    pygame.draw.circle(surf, RED, (350, 280), 20)
                    pygame.draw.circle(surf, BLUE, (450, 280), 20)
                    # Draw curtains
                    pygame.draw.rect(surf, (80, 0, 0), (250, 150, 50, 400))
                    pygame.draw.rect(surf, (80, 0, 0), (500, 150, 50, 400))

                elif config['type'] == 'dining':
                    # Draw tables
                    for i in range(6):
                        x = 100 + (i % 3) * 200
                        y = 200 + (i // 3) * 150
                        pygame.draw.rect(surf, (40, 40, 60), (x, y, 80, 80))
                        pygame.draw.circle(surf, (30, 30, 50),
                                           (x - 20, y + 20), 15)
                        pygame.draw.circle(surf, (30, 30, 50),
                                           (x + 100, y + 20), 15)

                elif config['type'] == 'hallway':
                    # Draw perspective hallway
                    pygame.draw.polygon(surf, (30, 35, 40),
                                        [(0, 250), (WINDOW_WIDTH // 2, 300),
                                         (WINDOW_WIDTH // 2, 500), (0, 450)])
                    pygame.draw.polygon(surf, (30, 35, 40),
                                        [(WINDOW_WIDTH, 250),
                                         (WINDOW_WIDTH // 2, 300),
                                         (WINDOW_WIDTH // 2, 500),
                                         (WINDOW_WIDTH, 450)])
                    # Draw ceiling lights
                    for i in range(1, 4):
                        x = i * (WINDOW_WIDTH // 4)
                        pygame.draw.ellipse(surf, (100, 100, 80),
                                            (x - 30, 80, 60, 20))

                elif config['type'] == 'backstage':
                    # Draw endoskeleton parts
                    pygame.draw.rect(surf, (100, 100, 100),
                                     (100, 300, 50, 100))
                    pygame.draw.rect(surf, (80, 80, 80), (200, 250, 80, 150))
                    pygame.draw.circle(surf, (120, 120, 120), (350, 200), 30)

                # Add static effect
                for _ in range(500):
                    x = random.randint(0, WINDOW_WIDTH - 1)
                    y = random.randint(0, WINDOW_HEIGHT - 1)
                    intensity = random.randint(50, 150)
                    surf.set_at((x, y), (intensity, intensity, intensity))

                self.images[camera_key] = surf
                print(f"Generated fallback image for {cam_id}")

    def generate_missing_freddy_sprites(self):
        """Generate fallback Freddy sprites for any missing external assets"""
        freddy_poses = ["waiting", "moving", "stage", "hallway", "door"]

        for pose in freddy_poses:
            if pose not in self.freddy_sprites:
                # Create fallback Freddy sprite
                freddy_surface = pygame.Surface((200, 300), pygame.SRCALPHA)

                # Draw basic Freddy shape (brown bear)
                pygame.draw.ellipse(freddy_surface, (101, 67, 33),
                                    (50, 100, 100, 150))  # Body
                pygame.draw.circle(freddy_surface, (139, 92, 46), (100, 80),
                                   40)  # Head

                # Eyes
                pygame.draw.circle(freddy_surface, (200, 200, 200), (85, 70),
                                   8)  # Left eye
                pygame.draw.circle(freddy_surface, (200, 200, 200), (115, 70),
                                   8)  # Right eye
                pygame.draw.circle(freddy_surface, (0, 0, 0), (85, 70),
                                   4)  # Left pupil
                pygame.draw.circle(freddy_surface, (0, 0, 0), (115, 70),
                                   4)  # Right pupil

                # Pose-specific modifications
                if pose == "door":
                    # Make eyes glow red for door pose
                    pygame.draw.circle(freddy_surface, (255, 0, 0), (85, 70),
                                       6)
                    pygame.draw.circle(freddy_surface, (255, 0, 0), (115, 70),
                                       6)

                self.freddy_sprites[pose] = freddy_surface

    def generate_missing_ui_elements(self):
        """Generate fallback UI elements for any missing external assets"""
        ui_elements = [
            "button_normal", "button_hover", "door_button", "light_button",
            "camera_button"
        ]

        for element in ui_elements:
            if element not in self.ui_elements:
                ui_surface = pygame.Surface((120, 40), pygame.SRCALPHA)

                if "button" in element:
                    if "hover" in element:
                        color = (80, 80, 80)
                        border_color = (150, 150, 150)
                    elif "door" in element:
                        color = (100, 50, 50)
                        border_color = (200, 100, 100)
                    elif "light" in element:
                        color = (100, 100, 50)
                        border_color = (200, 200, 100)
                    elif "camera" in element:
                        color = (50, 50, 100)
                        border_color = (100, 100, 200)
                    else:
                        color = (60, 60, 60)
                        border_color = (120, 120, 120)

                    pygame.draw.rect(ui_surface, color, (0, 0, 120, 40))
                    pygame.draw.rect(ui_surface, border_color, (0, 0, 120, 40),
                                     2)

                self.ui_elements[element] = ui_surface

    def generate_door_frames(self):
        """Generate door animation frames"""
        self.images['door_frames'] = []

        for i in range(11):  # 0 = open, 10 = closed
            frame = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                   pygame.SRCALPHA)
            progress = i / 10

            # Left door
            left_width = int(180 * progress)
            if left_width > 0:
                pygame.draw.rect(frame, (74, 52, 40),
                                 (20, 225, left_width, 150))
                pygame.draw.rect(frame, (94, 72, 60),
                                 (20, 225, left_width, 150), 3)
                if progress > 0.5:
                    pygame.draw.circle(frame, YELLOW,
                                       (20 + left_width - 20, 300), 5)

            # Right door
            right_width = int(180 * progress)
            if right_width > 0:
                pygame.draw.rect(
                    frame, (74, 52, 40),
                    (WINDOW_WIDTH - 20 - right_width, 225, right_width, 150))
                pygame.draw.rect(
                    frame, (94, 72, 60),
                    (WINDOW_WIDTH - 20 - right_width, 225, right_width, 150),
                    3)
                if progress > 0.5:
                    pygame.draw.circle(
                        frame, YELLOW,
                        (WINDOW_WIDTH - 20 - right_width + 20, 300), 5)

            self.images['door_frames'].append(frame)

    def generate_light_overlays(self):
        """Generate light overlay effects"""
        # Left light
        left_light = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                    pygame.SRCALPHA)
        for i in range(100):
            alpha = int(150 * math.exp(-i * 0.03))
            if alpha > 0:
                pygame.draw.polygon(left_light, (255, 255, 136, alpha),
                                    [(0, 150), (0, 450),
                                     (400 + i * 2, 375 - i),
                                     (400 + i * 2, 225 + i)])
        self.images['light_left'] = left_light

        # Right light
        right_light = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                     pygame.SRCALPHA)
        for i in range(100):
            alpha = int(150 * math.exp(-i * 0.03))
            if alpha > 0:
                pygame.draw.polygon(right_light, (255, 255, 136, alpha),
                                    [(WINDOW_WIDTH, 150), (WINDOW_WIDTH, 450),
                                     (WINDOW_WIDTH - 400 - i * 2, 375 - i),
                                     (WINDOW_WIDTH - 400 - i * 2, 225 + i)])
        self.images['light_right'] = right_light

    def play_sound(self, sound_name: str, volume: float = 0.5):
        """Play a sound effect"""
        if not audio_enabled or sound_name not in self.sounds:
            return

        try:
            sound = self.sounds[sound_name]
            sound.set_volume(volume)
            sound.play()
        except pygame.error:
            # Silently fail if audio playback fails
            pass


class FreddyAI:
    """Enhanced Freddy AI with state-based behavior"""

    def __init__(self, difficulty: int = 4, asset_manager=None):
        self.difficulty = difficulty
        self.asset_manager = asset_manager
        self.location = 'CAM1A'  # Start at Show Stage

        # Define possible movement connections for each camera
        self.movement_connections = {
            'CAM1A': ['CAM1B', 'CAM5'],  # Show Stage -> Dining Area or Backstage
            'CAM1B': ['CAM7', 'CAM6', 'CAM1A'],  # Dining Area -> Restrooms, Kitchen, or back to Stage
            'CAM1C': ['CAM2A'],  # Pirate Cove -> West Hall (not used by Freddy normally)
            'CAM2A': ['CAM2B', 'CAM1B'],  # West Hall -> West Corner or Dining Area
            'CAM2B': ['CAM2A'],  # West Hall Corner -> West Hall (retreat only)
            'CAM3': ['CAM7', 'CAM4A'],  # Supply Closet -> Restrooms or East Hall
            'CAM4A': ['CAM4B', 'CAM3', 'CAM6'],  # East Hall -> East Corner, Supply Closet, or Kitchen
            'CAM4B': ['CAM4A'],  # East Hall Corner -> East Hall (retreat only)
            'CAM5': ['CAM1A', 'CAM6'],  # Backstage -> Show Stage or Kitchen
            'CAM6': ['CAM4A', 'CAM1B', 'CAM5'],  # Kitchen -> East Hall, Dining Area, or Backstage
            'CAM7': ['CAM6', 'CAM1B', 'CAM3']  # Restrooms -> Kitchen, Dining Area, or Supply Closet
        }

        # Define retreat paths (where Freddy can go when blocked)
        self.retreat_locations = ['CAM1A', 'CAM1B', 'CAM6', 'CAM7', 'CAM5']

        self.current_path_index = 0  # Keep for compatibility, but won't be used for linear pathing
        self.last_move_time = pygame.time.get_ticks()
        self.move_delay = max(2000, 8000 - (difficulty * 800))
        self.aggression_level = 0.0
        self.state = FreddyState.WAITING
        self.triggered = False
        self.is_visible = True
        self.attack_delay = 4000
        self.attack_start_time = None
        self.frustration_level = 0.0
        self.time_since_last_seen = 0
        self.breathing_channel = None

        print(
            f"Freddy AI initialized - Difficulty: {difficulty}, Move Delay: {self.move_delay}ms"
        )

    def reset(self, difficulty: int = 4, asset_manager=None):
        """Reset Freddy to initial state"""
        self.difficulty = difficulty
        if asset_manager:
            self.asset_manager = asset_manager
        self.location = 'CAM1A'
        self.current_path_index = 0  # Keep for compatibility
        self.last_move_time = pygame.time.get_ticks()
        self.move_delay = max(2000, 8000 - (difficulty * 800))
        self.aggression_level = 0.0
        self.state = FreddyState.WAITING
        self.triggered = False
        self.is_visible = True
        self.attack_start_time = None
        self.frustration_level = 0.0
        self.time_since_last_seen = 0

        # Stop breathing audio if playing
        if self.breathing_channel and self.breathing_channel.get_busy():
            self.breathing_channel.stop()
            self.breathing_channel = None

    def update(self, office_manager, camera_system, power_manager):
        """Update Freddy's AI behavior"""
        now = pygame.time.get_ticks()

        # Increase aggression over time
        self.aggression_level += 0.0001 * self.difficulty

        # Update behavior based on current state
        if self.state == FreddyState.WAITING:
            self._update_waiting_behavior(now, office_manager, camera_system)
        elif self.state == FreddyState.MOVING:
            self._update_moving_behavior(now, office_manager, camera_system)
        elif self.state == FreddyState.STALKING:
            self._update_stalking_behavior(now, office_manager, camera_system)
        elif self.state == FreddyState.ATTACKING:
            self._update_attacking_behavior(now, office_manager, camera_system)

        # Update frustration if player is watching too much
        if camera_system.is_open and camera_system.current_camera == self.location:
            self.time_since_last_seen = 0
            self.frustration_level += 0.001
        else:
            self.time_since_last_seen += 1
            self.frustration_level = max(0, self.frustration_level - 0.0005)

        # Special behaviors based on power level
        if power_manager.level < 20:
            self.aggression_level += 0.002
            self.move_delay = int(self.move_delay *
                                  0.95)  # Move faster when power is low

        # Update breathing audio based on proximity
        self._update_breathing_audio()

    def _update_waiting_behavior(self, now, office_manager, camera_system):
        """Update waiting behavior state"""
        time_since_last_move = now - self.last_move_time
        adjusted_delay = self.move_delay * (1 - self.aggression_level * 0.5)

        if time_since_last_move > adjusted_delay:
            move_chance = self._calculate_move_chance(office_manager,
                                                      camera_system)

            if random.random() < move_chance:
                self._initiate_movement()
            else:
                self.last_move_time = now

    def _update_moving_behavior(self, now, office_manager, camera_system):
        """Update moving behavior state"""
        move_duration = 2000 + random.randint(0, 2000)

        if now - self.last_move_time > move_duration:
            self._complete_movement()

    def _update_stalking_behavior(self, now, office_manager, camera_system):
        """Update stalking behavior state"""
        if self.location == 'CAM4B':  # At the door
            if office_manager.right_door_closed:
                # Door is closed, retreat
                self.frustration_level += 0.01
                print("Freddy blocked by door, retreating...")
                self._retreat()
            elif not camera_system.is_open or camera_system.current_camera != 'CAM4B':
                # Player not watching, prepare attack
                if self.attack_start_time is None:
                    self.attack_start_time = now
                    print("Freddy preparing to attack...")

                if now - self.attack_start_time > self.attack_delay:
                    self._initiate_attack()
            else:
                # Player is watching, stay put but increase frustration
                self.attack_start_time = None
                self.frustration_level += 0.002

    def _update_attacking_behavior(self, now, office_manager, camera_system):
        """Update attacking behavior state"""
        self.triggered = True

    def _calculate_move_chance(self, office_manager, camera_system):
        """Calculate the chance of Freddy moving"""
        base_chance = 0.1 + (self.difficulty * 0.02)

        # Increase chance based on aggression and frustration
        base_chance += self.aggression_level * 0.5
        base_chance += self.frustration_level * 0.3

        # Reduce chance if being watched
        if camera_system.is_open and camera_system.current_camera == self.location:
            base_chance *= 0.3

        # Reduce chance if cameras are being used frequently
        if camera_system.is_open:
            base_chance *= 0.7

        # Special behavior at the door
        if self.location == 'CAM4B':
            if office_manager.right_door_closed:
                base_chance = 0.8  # High chance to retreat
            else:
                base_chance = 0.05  # Low chance to move back

        return max(0.0, min(1.0, base_chance))

    def _initiate_movement(self):
        """Start movement to next location"""
        print(f"Freddy starting move from {self.location}")
        self.state = FreddyState.MOVING
        self.last_move_time = pygame.time.get_ticks()
        self.is_visible = False

        # Play footsteps sound when Freddy moves
        self._play_footsteps()

    def _complete_movement(self):
        """Complete movement to next location"""
        # Get possible destinations from current location
        possible_destinations = self.movement_connections.get(self.location, [])

        if not possible_destinations:
            # No valid destinations, stay put
            self.is_visible = True
            self.state = FreddyState.WAITING
            print(f"Freddy has no valid moves from {self.location}, staying put")
            return

        # Choose destination based on weighted probabilities
        next_location = self._choose_next_location(possible_destinations)

        # Move to chosen location
        self.location = next_location
        self.is_visible = True

        # Check if reached the door for stalking
        if self.location == 'CAM4B':
            self.state = FreddyState.STALKING
            print("Freddy reached the door, now stalking...")
        else:
            self.state = FreddyState.WAITING

        print(f"Freddy moved to {self.location}")

    def _retreat(self):
        """Move back to a random retreat location"""
        # High chance to go back to a retreat location, low chance to stay nearby
        if random.random() < 0.8:
            # Go to a random retreat location
            retreat_location = random.choice(self.retreat_locations)
            self.location = retreat_location
            print(f"Freddy retreated to {self.location}")
        else:
            # Move to a connected location (if available)
            possible_moves = self.movement_connections.get(self.location, [])
            if possible_moves:
                # Filter out CAM4B to avoid immediate return to door
                filtered_moves = [loc for loc in possible_moves if loc != 'CAM4B']
                if filtered_moves:
                    self.location = random.choice(filtered_moves)
                    print(f"Freddy moved away from door to {self.location}")

        self.state = FreddyState.WAITING
        self.attack_start_time = None
        self.last_move_time = pygame.time.get_ticks()

    def _choose_next_location(self, possible_destinations):
        """Choose next location from possible destinations with weighted probabilities"""
        if not possible_destinations:
            return self.location

        # Create weights favoring progression toward the office
        weights = []
        for dest in possible_destinations:
            # Base weight
            weight = 1.0

            # Increase weight for locations closer to office (CAM4B)
            office_progression_bonus = {
                'CAM4B': 5.0,  # Highest priority - the door
                'CAM4A': 3.0,  # East Hall - direct path to door
                'CAM6': 2.0,   # Kitchen - central location
                'CAM7': 1.5,   # Restrooms - middle progression
                'CAM1B': 1.2,  # Dining Area - early progression
                'CAM5': 1.0,   # Backstage - neutral
                'CAM1A': 0.5,  # Show Stage - backward movement
                'CAM3': 1.8,   # Supply Closet - alternative path
                'CAM2A': 0.8,  # West Hall - less direct
                'CAM2B': 0.3   # West Corner - furthest from goal
            }

            weight *= office_progression_bonus.get(dest, 1.0)

            # Increase weight based on aggression level
            weight *= (1.0 + self.aggression_level)

            # Reduce weight for returning to previous location (avoid ping-ponging)
            if hasattr(self, 'previous_location') and dest == self.previous_location:
                weight *= 0.3

            weights.append(weight)

        # Choose destination based on weights
        total_weight = sum(weights)
        if total_weight == 0:
            return random.choice(possible_destinations)

        # Weighted random selection
        rand_val = random.random() * total_weight
        cumulative = 0
        for i, weight in enumerate(weights):
            cumulative += weight
            if rand_val <= cumulative:
                # Store previous location to avoid ping-ponging
                self.previous_location = self.location
                return possible_destinations[i]

        # Fallback
        return possible_destinations[-1]

    def _initiate_attack(self):
        """Initiate attack sequence"""
        print("Freddy is attacking!")
        self.state = FreddyState.ATTACKING
        self.triggered = True

    def get_distance_from_office(self):
        """Get relative distance from office for audio positioning"""
        distances = {
            'CAM1A': 1.0,  # Show Stage - far
            'CAM1B': 0.8,  # Dining Area
            'CAM7': 0.6,  # Restrooms
            'CAM6': 0.5,  # Kitchen
            'CAM4A': 0.3,  # East Hall
            'CAM4B': 0.1  # East Hall Corner - very close
        }
        return distances.get(self.location, 1.0)

    def _update_breathing_audio(self):
        """Update breathing audio based on Freddy's proximity"""
        try:
            # Use instance asset_manager reference
            if self.asset_manager is None or 'breathing' not in self.asset_manager.sounds:
                return

            # Calculate volume based on distance (closer = louder)
            distance = self.get_distance_from_office()
            # Invert distance so closer = higher volume with minimum audible level
            volume = max(0.4, min(
                1.0, 1.0 - distance))  # Minimum 0.4 so it's always audible

            # Play if Freddy is close and not at starting position
            if distance < 0.9 and self.location != 'CAM1A':  # Increased range
                if self.breathing_channel is None or not self.breathing_channel.get_busy(
                ):
                    # Start breathing loop
                    breathing_sound = self.asset_manager.sounds['breathing']
                    self.breathing_channel = breathing_sound.play(
                        -1)  # Loop infinitely
                    print(
                        f"Started breathing audio at {self.location} with volume {volume:.2f}"
                    )

                if self.breathing_channel:
                    self.breathing_channel.set_volume(volume)
                    print(
                        f"Updated breathing volume to {volume:.2f} at {self.location}"
                    )
            else:
                # Stop breathing if too far away
                if self.breathing_channel and self.breathing_channel.get_busy(
                ):
                    self.breathing_channel.stop()
                    self.breathing_channel = None
                    print("Stopped breathing audio - too far away")

        except Exception as e:
            print(f"Error with breathing audio: {e}")

    def _play_footsteps(self):
        """Play footsteps sound effect"""
        try:
            # Use instance asset_manager reference
            if self.asset_manager is None:
                return

            if 'footsteps_file' in self.asset_manager.sounds:
                self.asset_manager.sounds['footsteps_file'].play()
                print("Playing footsteps sound")
            elif 'footsteps' in self.asset_manager.sounds:
                self.asset_manager.sounds['footsteps'].play()
                print("Playing generated footsteps sound")
        except Exception as e:
            print(f"Error playing footsteps: {e}")


class CameraSystem:
    """Enhanced camera monitoring system"""

    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager
        self.cameras = self._initialize_cameras()
        self.current_camera = 'CAM1A'
        self.is_open = False
        self.static_level = 0.1
        self.malfunction_chance = 0.02
        self.camera_ui_buttons = []
        self._setup_camera_ui()

    def _initialize_cameras(self):
        """Initialize camera data"""
        return {
            'CAM1A': {
                'name': 'Show Stage',
                'position': (1, 0),
                'working': True
            },
            'CAM1B': {
                'name': 'Dining Area',
                'position': (1, 1),
                'working': True
            },
            'CAM1C': {
                'name': 'Pirate Cove',
                'position': (0, 1),
                'working': True
            },
            'CAM2A': {
                'name': 'West Hall',
                'position': (0, 2),
                'working': True
            },
            'CAM2B': {
                'name': 'West Hall Corner',
                'position': (0, 3),
                'working': True
            },
            'CAM3': {
                'name': 'Supply Closet',
                'position': (1, 2),
                'working': True
            },
            'CAM4A': {
                'name': 'East Hall',
                'position': (2, 2),
                'working': True
            },
            'CAM4B': {
                'name': 'East Hall Corner',
                'position': (2, 3),
                'working': True
            },
            'CAM5': {
                'name': 'Backstage',
                'position': (2, 0),
                'working': True
            },
            'CAM6': {
                'name': 'Kitchen',
                'position': (2, 1),
                'working': True
            },
            'CAM7': {
                'name': 'Restrooms',
                'position': (1, 3),
                'working': True
            }
        }

    def _setup_camera_ui(self):
        """Setup camera UI button layout with room layout"""
        self.camera_ui_buttons = []

        # Initialize camera buttons - rects will be updated in render method
        for cam_id in self.cameras:
            self.camera_ui_buttons.append({
                'id': cam_id,
                'rect': pygame.Rect(0, 0, 50, 45),  # Default size, position updated in render
                'name': self.cameras[cam_id]['name']
            })

    def toggle_camera_system(self):
        """Toggle camera system on/off"""
        self.is_open = not self.is_open
        self.asset_manager.play_sound('camera', 0.7)
        print(f"Camera system {'opened' if self.is_open else 'closed'}")

    def switch_camera(self, camera_id: str):
        """Switch to a specific camera"""
        if camera_id in self.cameras and self.cameras[camera_id]['working']:
            self.current_camera = camera_id
            self.asset_manager.play_sound('camera', 0.3)
            print(
                f"Switched to {camera_id}: {self.cameras[camera_id]['name']}")

    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse clicks on camera UI"""
        if not self.is_open:
            return

        # Check close button first
        if hasattr(self, 'close_button_rect') and self.close_button_rect.collidepoint(pos):
            self.toggle_camera_system()
            return

        for button in self.camera_ui_buttons:
            if button['rect'].collidepoint(pos):
                self.switch_camera(button['id'])
                break

    def reset(self):
        """Reset camera system"""
        self.current_camera = 'CAM1A'
        self.is_open = False
        self.static_level = 0.1
        for camera in self.cameras.values():
            camera['working'] = True

    def render(self, screen: pygame.Surface, freddy_ai: FreddyAI):
        """Render camera system"""
        if not self.is_open:
            return

        # Draw the current camera image as full background
        camera_img_key = f'camera_{self.current_camera}'
        if camera_img_key in self.asset_manager.images:
            camera_img = pygame.transform.scale(
                self.asset_manager.images[camera_img_key],
                (WINDOW_WIDTH, WINDOW_HEIGHT))
            screen.blit(camera_img, (0, 0))
        else:
            # Fallback to black background
            screen.fill(BLACK)

        # Draw Freddy if he's in current camera and visible
        if (freddy_ai.location == self.current_camera and freddy_ai.is_visible
                and freddy_ai.state != FreddyState.MOVING):

            # Draw Freddy sprite - centered positioning
            freddy_x = WINDOW_WIDTH // 2  # Center positioning
            freddy_y = WINDOW_HEIGHT // 2 + 50  # Slightly below center

            # Choose sprite based on location and state
            sprite_key = "stage" if freddy_ai.location == "CAM1A" else "waiting"
            if freddy_ai.state == FreddyState.STALKING:
                sprite_key = "door"
            elif freddy_ai.state == FreddyState.MOVING:
                sprite_key = "moving"

            if sprite_key in self.asset_manager.freddy_sprites:
                freddy_sprite = self.asset_manager.freddy_sprites[sprite_key]
                sprite_rect = freddy_sprite.get_rect(center=(freddy_x, freddy_y))
                screen.blit(freddy_sprite, sprite_rect)
            else:
                # Fallback to simple circles
                pygame.draw.circle(screen, (100, 50, 25), (freddy_x, freddy_y), 30)
                pygame.draw.circle(screen, RED, (freddy_x - 10, freddy_y - 10), 5)
                pygame.draw.circle(screen, RED, (freddy_x + 10, freddy_y - 10), 5)

        # Add static effect overlay
        static_intensity = self.static_level + random.random() * 0.1
        static_overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        for _ in range(int(300 * static_intensity)):
            x = random.randint(0, WINDOW_WIDTH - 1)
            y = random.randint(0, WINDOW_HEIGHT - 1)
            alpha = random.randint(20, 100)
            static_overlay.set_at((x, y), (255, 255, 255, alpha))
        screen.blit(static_overlay, (0, 0))

        # Draw camera info at top left
        font = self.asset_manager.fonts['medium']
        camera_name = self.cameras[self.current_camera]['name']
        name_text = font.render(f"{self.current_camera}: {camera_name}", True, WHITE)
        # Add black background for readability
        name_bg = pygame.Surface((name_text.get_width() + 20, name_text.get_height() + 10), pygame.SRCALPHA)
        name_bg.fill((0, 0, 0, 150))
        screen.blit(name_bg, (20, 80))  # Moved down to avoid overlap with night/time display
        screen.blit(name_text, (30, 85))

        # Draw camera selection UI in bottom-right corner
        map_x, map_y = WINDOW_WIDTH - 320, WINDOW_HEIGHT - 240
        map_width, map_height = 300, 220

        # Draw semi-transparent background for camera map
        map_bg = pygame.Surface((map_width, map_height), pygame.SRCALPHA)
        map_bg.fill((0, 0, 0, 180))
        screen.blit(map_bg, (map_x, map_y))

        # Draw camera grid layout similar to reference image
        self._draw_camera_grid(screen, map_x, map_y, freddy_ai)

        # Draw close cameras button
        close_button_rect = pygame.Rect(400, WINDOW_HEIGHT - 60, 130, 40)
        button_color = (80, 80, 80)
        
        # Check if mouse is hovering over button for visual feedback
        mouse_pos = pygame.mouse.get_pos()
        if close_button_rect.collidepoint(mouse_pos):
            button_color = (120, 120, 120)
        
        pygame.draw.rect(screen, button_color, close_button_rect)
        pygame.draw.rect(screen, WHITE, close_button_rect, 2)
        
        close_text = self.asset_manager.fonts['small'].render("Close Camera", True, WHITE)
        text_rect = close_text.get_rect(center=close_button_rect.center)
        screen.blit(close_text, text_rect)
        
        # Store button rect for click detection
        self.close_button_rect = close_button_rect

    def _draw_camera_grid(self, screen, map_x, map_y, freddy_ai):
        """Draw camera grid layout similar to FNAF reference"""
        # Define camera positions in a grid layout matching the reference image
        grid_positions = {
            'CAM1A': (150, 40),   # Show Stage - top center
            'CAM1B': (150, 80),   # Dining Area - center
            'CAM1C': (40, 80),    # Pirate Cove - left center
            'CAM5': (220, 40),    # Backstage - top right
            'CAM6': (220, 80),    # Kitchen - right center
            'CAM2A': (40, 120),   # West Hall - left bottom
            'CAM7': (150, 120),   # Restrooms - center bottom
            'CAM4A': (220, 120),  # East Hall - right bottom
            'CAM2B': (40, 160),   # West Hall Corner - left very bottom
            'CAM3': (150, 160),   # Supply Closet - center very bottom
            'CAM4B': (220, 160),  # East Hall Corner - right very bottom
        }

        # Draw camera buttons with text labels
        for cam_id, (rel_x, rel_y) in grid_positions.items():
            if cam_id not in self.cameras:
                continue

            # Position relative to map
            button_x = map_x + rel_x - 25
            button_y = map_y + rel_y - 15
            button_rect = pygame.Rect(button_x, button_y, 50, 30)

            # Draw button background
            button_color = (40, 40, 40)
            if cam_id == self.current_camera:
                button_color = (0, 80, 0)  # Green tint for current camera
            elif cam_id == freddy_ai.location and freddy_ai.is_visible:
                button_color = (80, 0, 0)  # Red tint for Freddy's location

            pygame.draw.rect(screen, button_color, button_rect)

            # Draw border and highlight
            border_color = WHITE
            border_width = 2

            if cam_id == self.current_camera:
                border_color = GREEN
                border_width = 3
            elif cam_id == freddy_ai.location and freddy_ai.is_visible:
                border_color = RED
                border_width = 3

            pygame.draw.rect(screen, border_color, button_rect, border_width)

            # Draw camera label inside the button
            label_font = self.asset_manager.fonts['tiny']
            label_text = label_font.render(cam_id, True, WHITE)
            label_rect = label_text.get_rect(center=button_rect.center)
            screen.blit(label_text, label_rect)

            # Update button rect for click detection
            extended_rect = pygame.Rect(button_x, button_y, 50, 30)

            # Update the button in our UI list
            for ui_button in self.camera_ui_buttons:
                if ui_button['id'] == cam_id:
                    ui_button['rect'] = extended_rect
                    break


class OfficeManager:
    """Manages office environment and controls"""

    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager
        self.left_door_closed = False
        self.right_door_closed = False
        self.left_light_on = False
        self.right_light_on = False

        # Current office background state
        self.current_office_background = 'office_main'

        # Freddy detection states
        self.freddy_at_right_door = False  # CAM4B
        self.freddy_at_left_door = False   # CAM2B

        # Light timers
        self.left_light_timer = 0
        self.right_light_timer = 0
        self.light_duration = 2000  # 2 seconds

        # Power outage effects
        self.power_outage_active = False
        self.glitch_start_time = 0
        self.glitch_flicker_interval = 100  # milliseconds between flickers
        self.last_glitch_toggle = 0
        self.show_glitch = False

        # UI buttons
        self.ui_buttons = self._setup_ui_buttons()

    def _setup_ui_buttons(self):
        """Setup office control UI buttons"""
        button_width, button_height = 100, 45

        return {
            'left_door':
            pygame.Rect(50, WINDOW_HEIGHT // 2 - 50, button_width,
                        button_height),
            'left_light':
            pygame.Rect(50, WINDOW_HEIGHT // 2 + 10, button_width,
                        button_height),
            'right_door':
            pygame.Rect(WINDOW_WIDTH - 150, WINDOW_HEIGHT // 2 - 50,
                        button_width, button_height),
            'right_light':
            pygame.Rect(WINDOW_WIDTH - 150, WINDOW_HEIGHT // 2 + 10,
                        button_width, button_height),
            'camera':
            pygame.Rect(WINDOW_WIDTH // 2 - 75, WINDOW_HEIGHT - 80, 150, 45)
        }

    def _update_office_background(self):
        """Update the office background image based on current state"""
        if self.current_office_background in self.asset_manager.images:
            self.asset_manager.images['office'] = self.asset_manager.images[self.current_office_background]
            print(f"Updated office background to: {self.current_office_background}")
        else:
            print(f"Warning: Office background {self.current_office_background} not found")

    def _update_freddy_detection(self, freddy_ai):
        """Update Freddy detection and office background accordingly"""
        # Check if Freddy is at CAM4B (right door)
        if freddy_ai.location == 'CAM4B' and freddy_ai.is_visible:
            if not self.freddy_at_right_door:
                self.freddy_at_right_door = True
                # Enable lights when Freddy is at the door, but don't disable them
                print("Freddy detected at right door! Use right light to see him.")
        else:
            if self.freddy_at_right_door:
                self.freddy_at_right_door = False
                # Return to normal background when Freddy leaves
                if not self.freddy_at_left_door and not self.left_door_closed and not self.right_door_closed:
                    self.current_office_background = 'office_main'
                    self._update_office_background()
                print("Freddy left right door area")

        # Check if Freddy is at CAM2B (left door)
        if freddy_ai.location == 'CAM2B' and freddy_ai.is_visible:
            if not self.freddy_at_left_door:
                self.freddy_at_left_door = True
                # Enable lights when Freddy is at the door, but don't disable them
                print("Freddy detected at left door! Use left light to see him.")
        else:
            if self.freddy_at_left_door:
                self.freddy_at_left_door = False
                # Return to normal background when Freddy leaves
                if not self.freddy_at_right_door and not self.left_door_closed and not self.right_door_closed:
                    self.current_office_background = 'office_main'
                    self._update_office_background()
                print("Freddy left left door area")

    def toggle_left_door(self):
        """Toggle left door"""
        if not self.left_door_closed:
            # Closing the door
            self.left_door_closed = True
            # Turn off left light if it's on
            if self.left_light_on:
                self.left_light_on = False
            if self.right_door_closed:
                self.current_office_background = 'office_main_both_doors'
            else:
                self.current_office_background = 'office_main_left_door'
        else:
            # Opening the door
            self.left_door_closed = False
            if self.right_door_closed:
                # Right door is closed, go to right door only
                self.current_office_background = 'office_main_right_door'
            else:
                # Normal state
                self.current_office_background = 'office_main'

        self._update_office_background()
        self.asset_manager.play_sound('door_slam', 0.8)
        print(f"Left door {'closed' if self.left_door_closed else 'opened'}")

    def toggle_right_door(self):
        """Toggle right door"""
        if not self.right_door_closed:
            # Closing the door
            self.right_door_closed = True
            # Turn off right light if it's on
            if self.right_light_on:
                self.right_light_on = False
            if self.left_door_closed:
                self.current_office_background = 'office_main_both_doors'
            else:
                self.current_office_background = 'office_main_right_door'
        else:
            # Opening the door
            self.right_door_closed = False
            if self.left_door_closed:
                # Left door is closed, go to left door only
                self.current_office_background = 'office_main_left_door'
            else:
                # Normal state
                self.current_office_background = 'office_main'

        self._update_office_background()
        self.asset_manager.play_sound('door_slam', 0.8)
        print(f"Right door {'closed' if self.right_door_closed else 'opened'}")

    def toggle_left_light(self):
        """Toggle left light"""
        # Check if left door is closed (disable light when door is closed)
        if self.left_door_closed:
            print("Cannot toggle left light while door is closed!")
            return        # Ignore if right light is currently on
        if self.current_office_background == 'office_right_light':
            print("Cannot toggle left light while right light is on")
            return

        if not self.left_light_on:
            # Turn light on
            if self.freddy_at_left_door:
                # Freddy is at left door, show him
                self.current_office_background = 'office_left_freddy'
            else:
                # Normal light
                self.current_office_background = 'office_left_light'
            self.left_light_on = True
            self.left_light_timer = pygame.time.get_ticks()
        else:
            # Turn light off
            if self.freddy_at_left_door or self.freddy_at_right_door:
                # Return to main but keep Freddy state tracked
                self.current_office_background = 'office_main'
            else:
                # Normal return to main
                self.current_office_background = 'office_main'
            self.left_light_on = False

        self._update_office_background()
        self.asset_manager.play_sound('light_switch', 0.6)
        print(f"Left light {'on' if self.left_light_on else 'off'}")

    def toggle_right_light(self):
        """Toggle right light"""
        # Check if right door is closed (disable light when door is closed)
        if self.right_door_closed:
            print("Cannot toggle right light while door is closed!")
            return

        # Ignore if left light is currently on
        if self.current_office_background == 'office_left_light':
            print("Cannot toggle right light while left light is on")
            return

        if not self.right_light_on:
            # Turn light on
            if self.freddy_at_right_door:
                # Freddy is at right door, show him
                self.current_office_background = 'office_right_freddy'
            else:
                # Normal light
                self.current_office_background = 'office_right_light'
            self.right_light_on = True
            self.right_light_timer = pygame.time.get_ticks()
        else:
            # Turn light off
            if self.freddy_at_left_door or self.freddy_at_right_door:
                # Return to main but keep Freddy state tracked
                self.current_office_background = 'office_main'
            else:
                # Normal return to main
                self.current_office_background = 'office_main'
            self.right_light_on = False

        self._update_office_background()
        self.asset_manager.play_sound('light_switch', 0.6)
        print(f"Right light {'on' if self.right_light_on else 'off'}")

    def handle_click(self, pos: Tuple[int, int], camera_system):
        """Handle mouse clicks on office controls"""
        if self.ui_buttons['left_door'].collidepoint(pos):
            self.toggle_left_door()
        elif self.ui_buttons['left_light'].collidepoint(pos):
            self.toggle_left_light()
        elif self.ui_buttons['right_door'].collidepoint(pos):
            self.toggle_right_door()
        elif self.ui_buttons['right_light'].collidepoint(pos):
            self.toggle_right_light()
        elif self.ui_buttons['camera'].collidepoint(pos):
            camera_system.toggle_camera_system()

    def update(self, freddy_ai=None):
        """Update office systems"""
        now = pygame.time.get_ticks()

        # Update Freddy detection if AI is provided
        if freddy_ai:
            self._update_freddy_detection(freddy_ai)

        # Auto-turn off lights after duration
        if self.left_light_on and now - self.left_light_timer > self.light_duration:
            self.left_light_on = False
            if not self.freddy_at_left_door and not self.freddy_at_right_door:
                self.current_office_background = 'office_main'
            self._update_office_background()
            print("Left light auto-turned off")

        if self.right_light_on and now - self.right_light_timer > self.light_duration:
            self.right_light_on = False
            if not self.freddy_at_left_door and not self.freddy_at_right_door:
                self.current_office_background = 'office_main'
            self._update_office_background()
            print("Right light auto-turned off")

        # Handle power outage effects
        self._update_power_outage_effects(now)

    def _update_power_outage_effects(self, current_time):
        """Update power outage visual and audio effects"""
        # Check if we should show glitch effects
        if current_time - self.last_glitch_toggle > self.glitch_flicker_interval:
            self.show_glitch = not self.show_glitch
            self.last_glitch_toggle = current_time

    def trigger_power_outage(self):
        """Trigger power outage effects"""
        if not self.power_outage_active:
            self.power_outage_active = True
            self.glitch_start_time = pygame.time.get_ticks()
            self.asset_manager.play_sound('fnaf_static', 0.8)
            print("Power outage effects activated!")

    def get_power_usage(self, camera_open: bool) -> float:
        """Calculate current power usage"""
        usage = 1.0  # Base office usage

        if self.left_door_closed:
            usage += 1.2
        if self.right_door_closed:
            usage += 1.2
        if self.left_light_on:
            usage += 0.8
        if self.right_light_on:
            usage += 0.8
        if camera_open:
            usage += 0.5

        return usage

    def can_block_freddy(self) -> bool:
        """Check if Freddy can be blocked"""
        return self.right_door_closed  # Freddy comes from the right

    def reset(self):
        """Reset office to initial state"""
        self.left_door_closed = False
        self.right_door_closed = False
        self.left_light_on = False
        self.right_light_on = False
        self.current_office_background = 'office_main'
        self.freddy_at_right_door = False
        self.freddy_at_left_door = False
        self.left_light_timer = 0
        self.right_light_timer = 0
        self.power_outage_active = False
        self.show_glitch = False
        self._update_office_background()

    def render(self, screen: pygame.Surface):
        """Render office view and controls"""
        # Draw office background
        if 'office' in self.asset_manager.images:
            screen.blit(self.asset_manager.images['office'], (0, 0))

        # Draw glitch overlay during power outage or game over conditions
        if (self.power_outage_active and self.show_glitch
                and 'office_glitch' in self.asset_manager.images):
            screen.blit(self.asset_manager.images['office_glitch'], (0, 0))

        # Draw control buttons
        self._render_ui_buttons(screen)

    def _render_ui_buttons(self, screen: pygame.Surface):
        """Render UI control buttons"""
        font = self.asset_manager.fonts['small']

        # Left side controls
        left_door_color = RED if self.left_door_closed else DARK_GRAY
        left_light_color = YELLOW if self.left_light_on else DARK_GRAY

        pygame.draw.rect(screen, left_door_color, self.ui_buttons['left_door'])
        pygame.draw.rect(screen, WHITE, self.ui_buttons['left_door'], 2)
        door_text = font.render("DOOR", True, WHITE)
        door_rect = door_text.get_rect(
            center=self.ui_buttons['left_door'].center)
        screen.blit(door_text, door_rect)

        pygame.draw.rect(screen, left_light_color,
                         self.ui_buttons['left_light'])
        pygame.draw.rect(screen, WHITE, self.ui_buttons['left_light'], 2)
        light_text = font.render("LIGHT", True, WHITE)
        light_rect = light_text.get_rect(
            center=self.ui_buttons['left_light'].center)
        screen.blit(light_text, light_rect)

        # Right side controls
        right_door_color = RED if self.right_door_closed else DARK_GRAY
        right_light_color = YELLOW if self.right_light_on else DARK_GRAY

        pygame.draw.rect(screen, right_door_color,
                         self.ui_buttons['right_door'])
        pygame.draw.rect(screen, WHITE, self.ui_buttons['right_door'], 2)
        door_text = font.render("DOOR", True, WHITE)
        door_rect = door_text.get_rect(
            center=self.ui_buttons['right_door'].center)
        screen.blit(door_text, door_rect)

        pygame.draw.rect(screen, right_light_color,
                         self.ui_buttons['right_light'])
        pygame.draw.rect(screen, WHITE, self.ui_buttons['right_light'], 2)
        light_text = font.render("LIGHT", True, WHITE)
        light_rect = light_text.get_rect(
            center=self.ui_buttons['right_light'].center)
        screen.blit(light_text, light_rect)

        # Camera button
        camera_color = BLUE if not hasattr(
            self, '_camera_open') or not self._camera_open else GREEN
        pygame.draw.rect(screen, camera_color, self.ui_buttons['camera'])
        pygame.draw.rect(screen, WHITE, self.ui_buttons['camera'], 2)
        camera_text = font.render("CAMERAS", True, WHITE)
        camera_rect = camera_text.get_rect(
            center=self.ui_buttons['camera'].center)
        screen.blit(camera_text, camera_rect)


class PowerManager:
    """Manages power system"""

    def __init__(self):
        self.level = 99.0
        self.max_level = 100.0
        self.base_drain_rate = 0.008
        self.idle_drain_rate = 0.003  # Lower drain rate when idle
        self.last_update_time = pygame.time.get_ticks()
        self.power_outage = False
        self.emergency_mode = False
        self.warning_shown = False
        self.events = []

    def update(self, office_manager: OfficeManager,
               camera_system: CameraSystem):
        """Update power system"""
        if self.power_outage:
            return

        now = pygame.time.get_ticks()
        delta_time = (now - self.last_update_time) / 1000.0
        self.last_update_time = now

        # Check if player is idle (no cameras, doors, or lights active)
        is_idle = (not camera_system.is_open and 
                  not office_manager.left_door_closed and 
                  not office_manager.right_door_closed and 
                  not office_manager.left_light_on and 
                  not office_manager.right_light_on)

        # Use different drain rates based on activity
        if is_idle:
            # Just base office power consumption when idle
            drain = self.idle_drain_rate * delta_time * 60
        else:
            # Calculate power usage normally when active
            usage = office_manager.get_power_usage(camera_system.is_open)
            drain = self.base_drain_rate * usage * delta_time * 60

        self.level = max(0, self.level - drain)

        # Check for power events
        self._check_power_events()

    def _check_power_events(self):
        """Check for power-related events"""
        if self.level <= 20 and not self.warning_shown and self.level > 0:
            self.warning_shown = True
            print("POWER WARNING: Low power level!")

        if self.level <= 10 and not self.emergency_mode:
            self.emergency_mode = True
            self.base_drain_rate *= 1.5
            print("EMERGENCY MODE: Critical power level!")

        if self.level <= 0 and not self.power_outage:
            self.power_outage = True
            print("POWER OUTAGE: All systems offline!")
            # Trigger office outage effects via callback if available
            if hasattr(self, '_office_manager_callback'):
                self._office_manager_callback()

    def set_office_manager_callback(self, callback):
        """Set callback to trigger office effects on power outage"""
        self._office_manager_callback = callback

    def get_power_color(self) -> Tuple[int, int, int]:
        """Get power level color"""
        if self.level > 50:
            return GREEN
        elif self.level > 20:
            return YELLOW
        elif self.level > 10:
            return ORANGE
        else:
            return RED

    def get_usage_bars(self, office_manager: OfficeManager,
                       camera_system: CameraSystem) -> int:
        """Get power usage as number of bars (1-5)"""
        usage = office_manager.get_power_usage(camera_system.is_open)
        return min(5, max(1, int(usage)))

    def is_power_out(self) -> bool:
        """Check if power is out"""
        return self.power_outage

    def reset(self):
        """Reset power system"""
        self.level = 99.0
        self.power_outage = False
        self.emergency_mode = False
        self.warning_shown = False
        self.base_drain_rate = 0.008
        self.idle_drain_rate = 0.003
        self.last_update_time = pygame.time.get_ticks()
        self.events = []


class Game:
    """Main game class"""

    def __init__(self):
        self.state = GameState.MAIN_MENU
        self.difficulty = 4
        self.night = 1
        self.max_nights = 7
        self.game_time = 0  # In-game minutes (0 = 12AM, 360 = 6AM)
        self.real_time_start = 0
        self.time_scale = 500  # 1 real second = 2 game minutes (twice as fast)
        self.custom_difficulty = False
        self.night_difficulties = self._setup_night_difficulties()

        # Database integration
        try:
            self.db_manager = DatabaseManager()
            self.db_enabled = True
            print("Database connected successfully")
        except Exception as e:
            print(f"Database connection failed: {e}")
            self.db_manager = None
            self.db_enabled = False

        # Player and session tracking
        self.player_name = "Anonymous"
        self.current_session_id = None
        self.session_stats = {
            'freddy_encounters': 0,
            'camera_uses': 0,
            'door_uses': 0,
            'light_uses': 0
        }

        # Initialize game systems
        self.asset_manager = AssetManager()
        self.freddy_ai = FreddyAI(self.difficulty, self.asset_manager)
        self.camera_system = CameraSystem(self.asset_manager)
        self.office_manager = OfficeManager(self.asset_manager)
        self.power_manager = PowerManager()

        # Connect power manager to office manager for outage effects
        self.power_manager.set_office_manager_callback(
            self.office_manager.trigger_power_outage)

        # UI elements
        self.menu_buttons = self._setup_menu_buttons()
        self.options_controls = self._setup_options_controls()

        # Game loop control
        self.running = True
        self.clock = pygame.time.Clock()

        # Initialize gesture controller
        self.gesture_controller = HandGestureController(WINDOW_WIDTH, WINDOW_HEIGHT)

        # Initialize player stats if database is available
        if self.db_enabled:
            self.db_manager.get_or_create_player(self.player_name)

    def _setup_night_difficulties(self):
        """Setup difficulty settings for each night"""
        return {
            1: {
                'freddy_difficulty': 2,
                'description': 'Night 1 - Easy introduction'
            },
            2: {
                'freddy_difficulty': 3,
                'description': 'Night 2 - Moderate challenge'
            },
            3: {
                'freddy_difficulty': 4,
                'description': 'Night 3 - Balanced difficulty'
            },
            4: {
                'freddy_difficulty': 5,
                'description': 'Night 4 - Challenging'
            },
            5: {
                'freddy_difficulty': 6,
                'description': 'Night 5 - Hard mode'
            },
            6: {
                'freddy_difficulty': 8,
                'description': 'Night 6 - Very hard'
            },
            7: {
                'freddy_difficulty': 10,
                'description': 'Night 7 - Custom Night'
            }
        }

    def get_current_difficulty(self):
        """Get difficulty for current night"""
        if self.custom_difficulty:
            return self.difficulty
        return self.night_difficulties.get(self.night,
                                           {}).get('freddy_difficulty', 4)

    def _setup_menu_buttons(self):
        """Setup main menu buttons"""
        button_width, button_height = 200, 60
        center_x = WINDOW_WIDTH // 2 - button_width // 2
        start_y = WINDOW_HEIGHT // 2 - 50

        return {
            'new_game':
            pygame.Rect(center_x, start_y, button_width, button_height),
            'night_select':
            pygame.Rect(center_x, start_y + 80, button_width, button_height),
            'options':
            pygame.Rect(center_x, start_y + 160, button_width, button_height),
            'exit':
            pygame.Rect(center_x, start_y + 240, button_width, button_height),
            'back':
            pygame.Rect(50, WINDOW_HEIGHT - 100, 100, 50),
            'restart':
            pygame.Rect(center_x, start_y + 80, button_width, button_height),
            'main_menu':
            pygame.Rect(center_x, start_y + 160, button_width, button_height),
            'continue':
            pygame.Rect(center_x, start_y, button_width, button_height),
            'custom_night':
            pygame.Rect(center_x, start_y + 240, button_width, button_height)
        }

    def _setup_options_controls(self):
        """Setup options menu controls"""
        return {
            'difficulty': pygame.Rect(400, 300, 200, 40),
            'volume': pygame.Rect(400, 400, 200, 20)
        }

    def handle_events(self):
        """Handle pygame events"""
        # Update gesture control
        gesture_mouse_pos, gesture_click = self.gesture_controller.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                    elif self.state in [GameState.OPTIONS, GameState.NIGHT_SELECT, GameState.CUSTOM_NIGHT]:
                        self.state = GameState.MAIN_MENU
                elif event.key == pygame.K_g:
                    # Toggle gesture control
                    self.gesture_controller.toggle_gesture_control()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self._handle_mouse_click(pygame.mouse.get_pos())

        # Handle gesture clicks
        if gesture_click and gesture_mouse_pos:
            self._handle_mouse_click(gesture_mouse_pos)

        # Handle gesture mouse motion
        if gesture_mouse_pos:
            # No need to pass the mouse position for now
            pass

    def _handle_keydown(self, key):
        """Handle keyboard input"""
        if self.state == GameState.PLAYING:
            if key == pygame.K_c:
                self.camera_system.toggle_camera_system()
                if self.camera_system.is_open:
                    self.track_action('camera_uses')
            elif key == pygame.K_a:
                self.office_manager.toggle_left_door()
                self.track_action('door_uses')
            elif key == pygame.K_d:
                self.office_manager.toggle_right_door()
                self.track_action('door_uses')
            elif key == pygame.K_q:
                self.office_manager.toggle_left_light()
                self.track_action('light_uses')
            elif key == pygame.K_e:
                self.office_manager.toggle_right_light()
                self.track_action('light_uses')
            elif key == pygame.K_g:
                # Toggle gesture control
                if self.gesture_controller.toggle():
                    print("Hand gesture control enabled")
                else:
                    print("Hand gesture control disabled")
            elif key == pygame.K_ESCAPE:
                if self.camera_system.is_open:
                    self.camera_system.toggle_camera_system()
                else:
                    self.state = GameState.MAIN_MENU

        elif self.state in [
                GameState.OPTIONS, GameState.GAME_OVER, GameState.WIN
        ]:
            if key == pygame.K_ESCAPE:
                self.state = GameState.MAIN_MENU

    def _handle_mouse_click(self, pos):
        """Handle mouse clicks"""
        if self.state == GameState.MAIN_MENU:
            if self.menu_buttons['new_game'].collidepoint(pos):
                self.night = 1
                self.custom_difficulty = False
                self.start_new_game()
            elif self.menu_buttons['night_select'].collidepoint(pos):
                self.state = GameState.NIGHT_SELECT
            elif self.menu_buttons['options'].collidepoint(pos):
                self.state = GameState.OPTIONS
            elif self.menu_buttons['exit'].collidepoint(pos):
                self.running = False

        elif self.state == GameState.OPTIONS:
            if self.menu_buttons['back'].collidepoint(pos):
                self.state = GameState.MAIN_MENU

        elif self.state == GameState.NIGHT_SELECT:
            if self.menu_buttons['back'].collidepoint(pos):
                self.state = GameState.MAIN_MENU
            elif self.menu_buttons['custom_night'].collidepoint(pos):
                self.state = GameState.CUSTOM_NIGHT
            else:
                # Check night selection buttons
                for night in range(1, 8):
                    night_button = pygame.Rect(50 + (night - 1) * 150, 300,
                                               120, 80)
                    if night_button.collidepoint(pos):
                        self.night = night
                        self.custom_difficulty = False
                        self.start_new_game()
                        break

        elif self.state == GameState.CUSTOM_NIGHT:
            if self.menu_buttons['back'].collidepoint(pos):
                self.state = GameState.NIGHT_SELECT
            else:
                # Handle difficulty slider (simplified)
                difficulty_slider = pygame.Rect(400, 350, 300, 20)
                if difficulty_slider.collidepoint(pos):
                    relative_x = pos[0] - difficulty_slider.x
                    self.difficulty = max(
                        1,
                        min(20, int(
                            (relative_x / difficulty_slider.width) * 20)))

                # Start custom night button
                start_button = pygame.Rect(400, 450, 150, 50)
                if start_button.collidepoint(pos):
                    self.night = 7
                    self.custom_difficulty = True
                    self.start_new_game()

        elif self.state == GameState.PLAYING:
            if not self.camera_system.is_open:
                self.office_manager.handle_click(pos, self.camera_system)
            else:
                self.camera_system.handle_click(pos)

        elif self.state == GameState.GAME_OVER:
            if self.menu_buttons['restart'].collidepoint(pos):
                self.start_new_game()
            elif self.menu_buttons['main_menu'].collidepoint(pos):
                self.state = GameState.MAIN_MENU

        elif self.state == GameState.WIN:
            if self.menu_buttons['continue'].collidepoint(pos):
                self.next_night()
            elif self.menu_buttons['main_menu'].collidepoint(pos):
                self.state = GameState.MAIN_MENU

    def start_new_game(self):
        """Start a new game"""
        self.state = GameState.PLAYING
        self.game_time = 0
        self.real_time_start = pygame.time.get_ticks()

        # Reset session stats
        self.session_stats = {
            'freddy_encounters': 0,
            'camera_uses': 0,
            'door_uses': 0,
            'light_uses': 0
        }

        # Start database session tracking
        if self.db_enabled:
            try:
                self.current_session_id = self.db_manager.start_game_session(
                    self.player_name, self.night,
                    self.get_current_difficulty())
                print(f"Started game session {self.current_session_id}")
            except Exception as e:
                print(f"Failed to start database session: {e}")

        # Reset all systems with current difficulty
        current_difficulty = self.get_current_difficulty()
        self.freddy_ai.reset(current_difficulty, self.asset_manager)
        self.camera_system.reset()
        self.office_manager.reset()
        self.power_manager.reset()

        # Test breathing audio to ensure it's loaded and working
        if 'breathing' in self.asset_manager.sounds:
            print("Testing breathing audio...")
            test_sound = self.asset_manager.sounds['breathing']
            test_sound.set_volume(0.5)
            test_sound.play()
            pygame.time.delay(1000)  # Play for 1 second
            test_sound.stop()
            print("Breathing audio test completed")

        print(
            f"Starting Night {self.night} - Difficulty {self.get_current_difficulty()}"
        )

    def track_action(self, action_type: str):
        """Track player actions for database statistics"""
        if action_type in self.session_stats:
            self.session_stats[action_type] += 1

    def track_freddy_encounter(self):
        """Track Freddy encounters for statistics"""
        self.session_stats['freddy_encounters'] += 1

    def get_player_stats(self):
        """Get current player statistics from database"""
        if self.db_enabled:
            try:
                return self.db_manager.get_player_stats(self.player_name)
            except Exception as e:
                print(f"Failed to get player stats: {e}")
        return None

    def get_leaderboard(self):
        """Get game leaderboard"""
        if self.db_enabled:
            try:
                return self.db_manager.get_leaderboard()
            except Exception as e:
                print(f"Failed to get leaderboard: {e}")
        return []

    def next_night(self):
        """Advance to next night"""
        if self.night < self.max_nights:
            self.night += 1
            self.start_new_game()
        else:
            print("All nights completed! You've survived the week!")
            self.state = GameState.MAIN_MENU

    def update_game_time(self):
        """Update in-game time"""
        if self.state != GameState.PLAYING:
            return

        now = pygame.time.get_ticks()
        elapsed = now - self.real_time_start
        self.game_time = elapsed // self.time_scale

        # Check if night is complete (6 AM = 360 minutes)
        if self.game_time >= 360:
            self.win_night()

    def win_night(self):
        """Handle night completion"""
        self.state = GameState.WIN

        # Record successful game session in database
        if self.db_enabled and self.current_session_id:
            try:
                self.db_manager.end_game_session(
                    self.current_session_id,
                    completed=True,
                    power_remaining=self.power_manager.power_level,
                    freddy_encounters=self.session_stats['freddy_encounters'],
                    camera_uses=self.session_stats['camera_uses'],
                    door_uses=self.session_stats['door_uses'],
                    light_uses=self.session_stats['light_uses'])
                print("Successful night recorded to database")
            except Exception as e:
                print(f"Failed to record night completion: {e}")

        self.asset_manager.play_sound('camera', 1.0)  # Victory sound
        print("6 AM! Night survived!")

    def game_over(self, reason: str):
        """Handle game over"""
        # Stop breathing audio if playing
        if hasattr(self.freddy_ai,
                   'breathing_channel') and self.freddy_ai.breathing_channel:
            self.freddy_ai.breathing_channel.stop()

        # Play jumpscare sequence with glitch flickering
        self._play_jumpscare_sequence()

        # Record game session end in database
        if self.db_enabled and self.current_session_id:
            try:
                self.db_manager.end_game_session(
                    self.current_session_id,
                    completed=False,
                    power_remaining=self.power_manager.level,
                    freddy_encounters=self.session_stats['freddy_encounters'],
                    camera_uses=self.session_stats['camera_uses'],
                    door_uses=self.session_stats['door_uses'],
                    light_uses=self.session_stats['light_uses'],
                    cause_of_death=reason)
                print("Game session recorded to database")
            except Exception as e:
                print(f"Failed to record game session: {e}")

        self.state = GameState.GAME_OVER
        print(f"Game Over: {reason}")

    def update(self):
        """Update game logic"""
        if self.state == GameState.PLAYING:
            self.update_game_time()

            # Update game systems
            self.freddy_ai.update(self.office_manager, self.camera_system,
                                  self.power_manager)
            self.power_manager.update(self.office_manager, self.camera_system)
            self.office_manager.update(self.freddy_ai)

            # Check win/lose conditions
            if self.power_manager.is_power_out():
                self.game_over("Power ran out!")
                return

            if (self.freddy_ai.triggered
                    and not self.office_manager.can_block_freddy()):
                self.game_over("Freddy got you!")
                return

    def render(self):
        """Render game graphics"""
        window.fill(BLACK)

        if self.state == GameState.MAIN_MENU:
            self._render_main_menu()
        elif self.state == GameState.OPTIONS:
            self._render_options()
        elif self.state == GameState.NIGHT_SELECT:
            self._render_night_select()
        elif self.state == GameState.CUSTOM_NIGHT:
            self._render_custom_night()
        elif self.state == GameState.PLAYING:
            self._render_game()
        elif self.state == GameState.GAME_OVER:
            self._render_game_over()
        elif self.state == GameState.WIN:
            self._render_win()

        pygame.display.flip()

    def _render_main_menu(self):
        """Render main menu"""
        # Title
        title_font = self.asset_manager.fonts['title']
        title_text = title_font.render("Five Nights at Freddy's", True, RED)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
        window.blit(title_text, title_rect)

        subtitle_text = self.asset_manager.fonts['medium'].render(
            "Enhanced Edition", True, WHITE)
        subtitle_rect = subtitle_text.get_rect(center=(WINDOW_WIDTH // 2, 200))
        window.blit(subtitle_text, subtitle_rect)

        # Menu buttons
        self._render_button(self.menu_buttons['new_game'], "NEW GAME", WHITE,
                            DARK_GRAY)
        self._render_button(self.menu_buttons['night_select'], "NIGHT SELECT",
                            WHITE, DARK_GRAY)
        self._render_button(self.menu_buttons['options'], "OPTIONS", WHITE,
                            DARK_GRAY)
        self._render_button(self.menu_buttons['exit'], "EXIT", WHITE,
                            DARK_GRAY)

    def _render_options(self):
        """Render options menu"""
        title_text = self.asset_manager.fonts['large'].render(
            "OPTIONS", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        window.blit(title_text, title_rect)

        # Difficulty setting
        diff_text = self.asset_manager.fonts['medium'].render(
            f"Difficulty: {self.difficulty}", True, WHITE)
        window.blit(diff_text, (300, 300))

        # Instructions
        inst_font = self.asset_manager.fonts['small']
        instructions = [
            "CONTROLS:", "A/D - Toggle left/right doors",
            "Q/E - Toggle left/right lights", "C - Toggle cameras",
            "G - Toggle hand gesture control", "ESC - Close cameras/Return to menu",
            "", "GESTURE CONTROLS:", "Point with index finger to move cursor",
            "Pinch (thumb + index finger) to click"
        ]

        for i, instruction in enumerate(instructions):
            inst_text = inst_font.render(instruction, True, WHITE)
            window.blit(inst_text, (300, 500 + i * 25))

        self._render_button(self.menu_buttons['back'], "BACK", WHITE,
                            DARK_GRAY)

    def _render_game(self):
        """Render main game"""
        # Render office view
        self.office_manager.render(window)

        # Render camera system if open
        if self.camera_system.is_open:
            self.camera_system.render(window, self.freddy_ai)

        # Render HUD
        self._render_hud()

    def _render_hud(self):
        """Render heads-up display"""
        font = self.asset_manager.fonts['medium']
        small_font = self.asset_manager.fonts['small']

        # Power display
        power_color = self.power_manager.get_power_color()
        power_text = font.render(f"Power: {int(self.power_manager.level)}%",
                                 True, power_color)
        window.blit(power_text, (WINDOW_WIDTH - 200, 20))

        # Usage bars
        usage_bars = self.power_manager.get_usage_bars(self.office_manager,
                                                       self.camera_system)
        usage_text = small_font.render(
            f"Usage: {'█' * usage_bars}{'░' * (5 - usage_bars)}", True, WHITE)
        window.blit(usage_text, (WINDOW_WIDTH - 200, 60))

        # Time display
        hour = self.game_time // 60
        display_hour = 12 if hour == 0 else hour
        time_text = font.render(f"{display_hour} AM", True, WHITE)
        window.blit(time_text, (WINDOW_WIDTH // 2 - 50, 20))

        # Night display
        night_text = font.render(f"Night {self.night}", True, WHITE)
        window.blit(night_text, (20, 20))

        # Gesture control status
        if self.gesture_controller.is_enabled():
            gesture_text = small_font.render("Gesture Control: ON", True, GREEN)
            window.blit(gesture_text, (20, 60))

            # Draw gesture cursor
            cursor_pos = self.gesture_controller.get_cursor_position()
            pygame.draw.circle(window, (0, 255, 255), cursor_pos, 8, 2)  # Cyan circle
            pygame.draw.circle(window, (255, 255, 255), cursor_pos, 4)   # White center

        # Debug info (if needed)
        if hasattr(self, 'debug_mode') and self.debug_mode:
            debug_info = [
                f"Freddy: {self.freddy_ai.location} ({self.freddy_ai.state.name})",
                f"Aggression: {self.freddy_ai.aggression_level:.3f}",
                f"Frustration: {self.freddy_ai.frustration_level:.3f}",
            ]

            for i, info in enumerate(debug_info):
                debug_text = small_font.render(info, True, GREEN)
                window.blit(debug_text, (10, WINDOW_HEIGHT - 100 + i * 20))

    def _render_game_over(self):
        """Render game over screen"""
        # Dark overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                 pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        window.blit(overlay, (0, 0))

        # Game over text
        game_over_text = self.asset_manager.fonts['title'].render(
            "GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2,
                                                         200))
        window.blit(game_over_text, game_over_rect)

        # Buttons
        self._render_button(self.menu_buttons['restart'], "TRY AGAIN", WHITE,
                            DARK_GRAY)
        self._render_button(self.menu_buttons['main_menu'], "MAIN MENU", WHITE,
                            DARK_GRAY)

    def _render_win(self):
        """Render win screen"""
        # Dark overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                 pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        window.blit(overlay, (0, 0))

        # Win text
        win_text = self.asset_manager.fonts['title'].render(
            "6 AM", True, GREEN)
        win_rect = win_text.get_rect(center=(WINDOW_WIDTH // 2, 200))
        window.blit(win_text, win_rect)

        survived_text = self.asset_manager.fonts['large'].render(
            "You survived the night!", True, WHITE)
        survived_rect = survived_text.get_rect(center=(WINDOW_WIDTH // 2, 280))
        window.blit(survived_text, survived_rect)

        # Buttons
        self._render_button(self.menu_buttons['continue'], "CONTINUE", WHITE,
                            DARK_GRAY)
        self._render_button(self.menu_buttons['main_menu'], "MAIN MENU", WHITE,
                            DARK_GRAY)

    def _render_night_select(self):
        """Render night selection screen"""
        window.fill(DARK_GRAY)

        # Title
        title_font = pygame.font.Font(None, 72)
        title = title_font.render("Select Night", True, GOLD)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
        window.blit(title, title_rect)

        # Night buttons
        for night in range(1, 8):
            button_rect = pygame.Rect(50 + (night - 1) * 150, 300, 120, 80)

            # Determine button color based on night
            if night <= 3:
                color = BLUE
            elif night <= 5:
                color = ORANGE
            elif night == 6:
                color = RED
            else:
                color = (128, 0, 128)  # Purple

            # Draw button
            pygame.draw.rect(window, color, button_rect)
            pygame.draw.rect(window, WHITE, button_rect, 3)

            # Night number
            night_font = pygame.font.Font(None, 48)
            night_text = night_font.render(str(night), True, WHITE)
            night_rect = night_text.get_rect(center=button_rect.center)
            window.blit(night_text, night_rect)

            # Difficulty info
            difficulty_info = self.night_difficulties.get(night, {})
            diff_text = f"Diff: {difficulty_info.get('freddy_difficulty', 4)}"
            diff_font = pygame.font.Font(None, 20)
            diff_surface = diff_font.render(diff_text, True, WHITE)
            diff_rect = diff_surface.get_rect(center=(button_rect.centerx,
                                                      button_rect.bottom + 15))
            window.blit(diff_surface, diff_rect)

        # Custom night button
        self._render_button(self.menu_buttons['custom_night'], "Custom Night",
                            WHITE, (128, 0, 128))

        # Back button
        self._render_button(self.menu_buttons['back'], "Back", WHITE, GRAY)

    def _render_custom_night(self):
        """Render custom night screen"""
        window.fill(DARK_GRAY)

        # Title
        title_font = pygame.font.Font(None, 72)
        title = title_font.render("Custom Night", True, (128, 0, 128))
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
        window.blit(title, title_rect)

        # Difficulty slider
        slider_rect = pygame.Rect(400, 350, 300, 20)
        pygame.draw.rect(window, GRAY, slider_rect)
        pygame.draw.rect(window, WHITE, slider_rect, 2)

        # Slider handle
        handle_x = slider_rect.x + (self.difficulty / 20) * slider_rect.width
        handle_rect = pygame.Rect(handle_x - 10, slider_rect.y - 5, 20, 30)
        pygame.draw.rect(window, GOLD, handle_rect)

        # Difficulty label
        diff_font = pygame.font.Font(None, 36)
        diff_text = diff_font.render(f"Freddy Difficulty: {self.difficulty}",
                                     True, WHITE)
        diff_rect = diff_text.get_rect(center=(WINDOW_WIDTH // 2, 300))
        window.blit(diff_text, diff_rect)

        # Instructions
        inst_font = pygame.font.Font(None, 24)
        instructions = [
            "Click on the slider to adjust Freddy's difficulty (1-20)",
            "Higher values make Freddy more aggressive",
            "Night 7 allows complete customization"
        ]
        for i, text in enumerate(instructions):
            inst_surface = inst_font.render(text, True, WHITE)
            inst_rect = inst_surface.get_rect(center=(WINDOW_WIDTH // 2,
                                                      180 + i * 25))
            window.blit(inst_surface, inst_rect)

        # Start button
        start_button = pygame.Rect(400, 450, 150, 50)
        self._render_button(start_button, "Start Night", WHITE, GREEN)

        # Back button
        self._render_button(self.menu_buttons['back'], "Back", WHITE, GRAY)

    def _play_jumpscare_sequence(self):
        """Play jumpscare sequence with glitch flickering"""
        if 'office_glitch' not in self.asset_manager.images:
            return

        # Get the glitch image
        glitch_image = self.asset_manager.images['office_glitch']
        office_image = self.asset_manager.images.get('office')

        # Scale images to window size
        glitch_scaled = pygame.transform.scale(glitch_image,
                                               (WINDOW_WIDTH, WINDOW_HEIGHT))
        office_scaled = pygame.transform.scale(
            office_image,
            (WINDOW_WIDTH, WINDOW_HEIGHT)) if office_image else None

        # Glitch flicker animation
        for _ in range(6):  # flicker 6 times
            # Show glitch
            window.blit(glitch_scaled, (0, 0))
            pygame.display.update()
            pygame.time.delay(100)  # visible for 100ms

            # Show normal office (or black if no office image)
            if office_scaled:
                window.blit(office_scaled, (0, 0))
            else:
                window.fill(BLACK)
            pygame.display.update()
            pygame.time.delay(60)  # blank for 60ms

        # Play jumpscare sound
        if 'jumpscare_file' in self.asset_manager.sounds:
            self.asset_manager.sounds['jumpscare_file'].play()
            print("Playing jumpscare sound")
        elif 'jumpscare' in self.asset_manager.sounds:
            self.asset_manager.sounds['jumpscare'].play()
            print("Playing generated jumpscare sound")

        # Wait for sound to play
        pygame.time.delay(2000)

    def _render_button(self, rect: pygame.Rect, text: str,
                       text_color: Tuple[int, int,
                                         int], bg_color: Tuple[int, int, int]):
        """Render a button"""
        mouse_pos = pygame.mouse.get_pos()
        if rect.collidepoint(mouse_pos):
            pygame.draw.rect(window, LIGHT_GRAY, rect)
        else:
            pygame.draw.rect(window, bg_color, rect)

        pygame.draw.rect(window, WHITE, rect, 2)

        button_text = self.asset_manager.fonts['medium'].render(
            text, True, text_color)
        text_rect = button_text.get_rect(center=rect.center)
        window.blit(button_text, text_rect)

    def run(self):
        """Main game loop"""
        print("Five Nights at Freddy's - Enhanced Edition")
        print("Starting game...")

        try:
            while self.running:
                self.handle_events()
                self.update()
                self.render()
                self.clock.tick(FPS)
        finally:
            # Clean up gesture controller
            self.gesture_controller.stop()
            pygame.quit()

    # Global reference for FreddyAI to access sounds


asset_manager = None


def main():
    """Main function"""
    global asset_manager
    game = Game()
    asset_manager = game.asset_manager  # Set global reference
    game.run()


if __name__ == "__main__":
    main()