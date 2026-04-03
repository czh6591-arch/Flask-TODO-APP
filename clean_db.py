import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db

app = create_app()

with app.app_context():
    # Drop all tables
    db.drop_all()
    print("All tables dropped successfully.")
    
    # Create all tables with new schema
    db.create_all()
    print("All tables created successfully with new schema.")
