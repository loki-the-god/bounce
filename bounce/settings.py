import pygame
import json
from os.path import join
from os import walk
from utils import resource_path

WIDTH, HEIGHT = 1280, 720
FRAMERATE: int = 60
TILE_SIZE: int = 80
GAP_SIZE: float = TILE_SIZE / 4
BALL_SIZE: tuple[int, int] = (50, 50)
ROCK_SIZE: tuple[int, int] = (40, 40)
PARTICLE_SIZE = (10, 10)
SMALL_GAP_SIZE: tuple[float, float] = (GAP_SIZE + 10, GAP_SIZE + 10)
COLORS = {
    "dark": {
        "tile": "#4d8ef7", 
        "ball": "#f57f25", 
        "background": "#333232", 
        "bg2": "#605C5C",
        "rock": "#464a37",
        "end": "#30ac30",
        "text": "#B1B3BC",
        "black": "#1F1D1D",
        "hover": "#FFFFFF",
        "launcher": "#E9E949",
        "portal": ["#CC3289", "#3f4785", "#9a60c6"],
        "particle": "#dd1c1c"
        },
    "light": {
        "tile": "#4d8ef7", 
        "ball": "#f57f25", 
        "background": "#C7C7C7", 
        "bg2": "#3A2F2F",
        "rock": "#464a37",
        "end": "#30ac30",
        "text": "#2B2B2D",
        "black": "#1F1D1D",
        "hover": "#4F4C4C",
        "launcher": "#B3B344",
        "portal": ["#CC3289", "#3f4785", "#9a60c6"],
        "particle": "#dd1c1c"
    }
    }
with open(resource_path(join("data", "levels.json"))) as fp:
    LEVEL_DATA = json.load(fp)

NUM_LEVELS = int(sorted(LEVEL_DATA.keys(), key=lambda x: int(x))[-1])