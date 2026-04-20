from app import app
from models import db, User, Note

with app.app_context():

    db.drop_all()
    db.create_all()

    user1 = User(username="john")
    user1.set_password("1234")

    user2 = User(username="mary")
    user2.set_password("1234")

    db.session.add_all([user1, user2])
    db.session.commit()

    note1 = Note(title="Shopping", content="Buy milk", user_id=1)
    note2 = Note(title="Homework", content="Finish Flask lab", user_id=1)
    note3 = Note(title="Gym", content="Leg day", user_id=2)

    db.session.add_all([note1, note2, note3])
    db.session.commit()

    print("Database seeded!")