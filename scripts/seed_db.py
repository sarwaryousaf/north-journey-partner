import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.utils.seeding import seed_all

if __name__ == "__main__":
    seed_all()
