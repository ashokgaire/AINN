"""Depth reading for Chapter 3: Problem Solving and Search. Split into four parts by topic."""

from depth_reading.ch3a import READING as _PROBLEM_AND_UNINFORMED
from depth_reading.ch3b import READING as _INFORMED_AND_HEURISTICS
from depth_reading.ch3c import READING as _LOCAL_AND_GAMES
from depth_reading.ch3d import READING as _HARD_ALGORITHMS

READING = {**_PROBLEM_AND_UNINFORMED, **_INFORMED_AND_HEURISTICS, **_LOCAL_AND_GAMES, **_HARD_ALGORITHMS}
