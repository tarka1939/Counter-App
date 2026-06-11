import sys
import os

# Ensure the root directory is in the path
sys.path.insert(0, os.path.dirname(__file__))

from counter_app.main import main

if __name__ == "__main__":
    main()
