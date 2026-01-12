from app import create_app, db
from app.models import Task

app = create_app()

with app.app_context():
    # Check if priority column exists
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    columns = inspector.get_columns('task')
    column_names = [col['name'] for col in columns]
    
    if 'priority' not in column_names:
        # Add priority column
        with db.engine.connect() as conn:
            conn.execute('ALTER TABLE task ADD COLUMN priority VARCHAR(20) DEFAULT "Medium"')
            conn.commit()
        print("Added priority column to task table")
    else:
        print("Priority column already exists")