"""
main.py
-------
Entry point for the Automated File Organizer.
Run:  python main.py
"""

import sys
import os

# Allow imports from src/ when running from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from app import FileOrganizerApp

if __name__ == "__main__":
    app = FileOrganizerApp()
    app.mainloop()
