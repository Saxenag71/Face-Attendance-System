from flask import Blueprint, request, jsonify
import bcrypt, jwt, datetime
from db import get_db

SECRET = "LEVEL4_SECRET_KEY"

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.json
    hashed = bcrypt.hashpw(data["password"].encode(), bcrypt.gensalt()).decode()

    db = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,'ADMIN')",
        (data["name"], data["email"], hashed)
    )
    db.commit()
    return jsonify({"msg": "Registration Successful"})

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE email=%s", (data["email"],))
    user = cur.fetchone()

    if not user:
        return jsonify({"msg": "User not found"})

    if bcrypt.checkpw(data["password"].encode(), user["password"].encode()):
        token = jwt.encode({
            "user_id": user["id"],
            "role": user["role"],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=5)
        }, SECRET, algorithm="HS256")

        return jsonify({"token": token})

    return jsonify({"msg": "Wrong password"})
