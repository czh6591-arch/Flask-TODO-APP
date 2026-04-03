from app import create_app, db
from app.models import Task, User

app = create_app()
with app.app_context():
    db.session.query(Task).delete()
    db.session.query(User).delete()
    db.session.commit()
    print('All test data cleared')