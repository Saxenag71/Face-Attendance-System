from flask import Flask, render_template
from flask_cors import CORS
from auth import auth_bp
from face import face_bp
from attendance import attendance_bp

app = Flask(__name__)
CORS(app)

# 🔹 Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(face_bp)
app.register_blueprint(attendance_bp)

# 🔹 PAGES
@app.route("/")
def login_page():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/add_face_page")
def add_face_page():
    return render_template("add_face.html")

@app.route("/scan_face_page")
def scan_face_page():
    return render_template("scan_face.html")

@app.route("/delete_face_page")
def delete_face_page():
    return render_template("delete_face.html")

# 🔹 START SERVER (ALWAYS LAST)
if __name__ == "__main__":
    app.run(debug=True)
