import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app import app as application

# Initialize DB at startup (safe due to IF NOT EXISTS)
from app import init_db
init_db()
