from app import create_app, db
from app.models import Task

app = create_app()

with app.app_context():
    db.create_all()
    
    from sqlalchemy import inspect, text
    
    inspector = inspect(db.engine)
    columns = [col['name'] for col in inspector.get_columns('task')]
    
    if 'emergency' not in columns:
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE task ADD COLUMN emergency VARCHAR(20) DEFAULT 'Normal' NOT NULL"))
            conn.commit()
        print("Added 'emergency' column to task table")
    
    if 'created_at' not in columns:
        from datetime import datetime
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE task ADD COLUMN created_at DATETIME"))
            conn.commit()
            conn.execute(text("UPDATE task SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"))
            conn.commit()
        print("Added 'created_at' column to task table")
    
    with db.engine.connect() as conn:
        result = conn.execute(text("UPDATE task SET emergency = 'Urgent' WHERE emergency = 'Very Emergency'"))
        if result.rowcount > 0:
            print(f"Updated {result.rowcount} tasks from 'Very Emergency' to 'Urgent'")
            conn.commit()
    
    with db.engine.connect() as conn:
        result = conn.execute(text("UPDATE task SET emergency = 'High' WHERE emergency = 'Emergency'"))
        if result.rowcount > 0:
            print(f"Updated {result.rowcount} tasks from 'Emergency' to 'High'")
            conn.commit()
    
    with db.engine.connect() as conn:
        result = conn.execute(text("UPDATE task SET emergency = 'Normal' WHERE emergency = 'Mild'"))
        if result.rowcount > 0:
            print(f"Updated {result.rowcount} tasks from 'Mild' to 'Normal'")
            conn.commit()

if __name__ == "__main__":
    app.run(debug=True)
