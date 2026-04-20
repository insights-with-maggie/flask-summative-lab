from flask import Flask, request
from flask_migrate import Migrate
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from config import Config
from models import db, bcrypt, User, Note

app = Flask(__name__)
app.config.from_object(Config)

# Extensions
db.init_app(app)
bcrypt.init_app(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)


# ---------------- HOME ----------------
@app.route("/")
def home():
    return {"message": "Flask Notes API Running"}, 200


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()

    if not data:
        return {"error": "JSON required"}, 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return {"error": "Username and password required"}, 400

    if User.query.filter_by(username=username).first():
        return {"error": "Username already exists"}, 400

    user = User(username=username)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return {"message": "User created successfully"}, 201


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        token = create_access_token(identity=str(user.id))
        return {"token": token}, 200

    return {"error": "Invalid credentials"}, 401


# ---------------- CURRENT USER ----------------
@app.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    return {
        "id": user.id,
        "username": user.username
    }, 200


# ---------------- GET NOTES ----------------
@app.route("/notes", methods=["GET"])
@jwt_required()
def get_notes():
    user_id = int(get_jwt_identity())

    page = request.args.get("page", 1, type=int)
    per_page = 5

    pagination = Note.query.filter_by(user_id=user_id).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    notes = []

    for note in pagination.items:
        notes.append({
            "id": note.id,
            "title": note.title,
            "content": note.content
        })

    return {
        "notes": notes,
        "page": page,
        "total_pages": pagination.pages,
        "total_items": pagination.total
    }, 200


# ---------------- CREATE NOTE ----------------
@app.route("/notes", methods=["POST"])
@jwt_required()
def create_note():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    title = data.get("title")
    content = data.get("content")

    note = Note(
        title=title,
        content=content,
        user_id=user_id
    )

    db.session.add(note)
    db.session.commit()

    return {"message": "Note created successfully"}, 201


# ---------------- UPDATE NOTE ----------------
@app.route("/notes/<int:id>", methods=["PATCH"])
@jwt_required()
def update_note(id):
    user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=id, user_id=user_id).first()

    if not note:
        return {"error": "Note not found"}, 404

    data = request.get_json()

    note.title = data.get("title", note.title)
    note.content = data.get("content", note.content)

    db.session.commit()

    return {"message": "Note updated successfully"}, 200


# ---------------- DELETE NOTE ----------------
@app.route("/notes/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_note(id):
    user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=id, user_id=user_id).first()

    if not note:
        return {"error": "Note not found"}, 404

    db.session.delete(note)
    db.session.commit()

    return {"message": "Note deleted successfully"}, 200


if __name__ == "__main__":
    app.run(debug=True)