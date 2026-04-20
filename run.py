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
            conn.execute(text("ALTER TABLE task ADD COLUMN emergency VARCHAR(20) DEFAULT 'Mild' NOT NULL"))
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

if __name__ == "__main__":
    app.run(debug=True)
