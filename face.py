import time
from flask import Blueprint, jsonify, request
import cv2, uuid, os, face_recognition, jwt
from db import get_db
from auth import SECRET

face_bp = Blueprint("face", __name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_DIR = os.path.join(BASE_DIR, "static", "faces")
os.makedirs(FACE_DIR, exist_ok=True)

def admin_only(token):
    data = jwt.decode(token, SECRET, algorithms=["HS256"])
    return data["user_id"]

@face_bp.route("/add_face_camera")
def add_face_camera():
    token = request.headers.get("Authorization")
    user_id = admin_only(token)

    employee_name = request.args.get("name")
    if not employee_name:
        return jsonify({"msg": "Employee name required"})

    employee_id = "EMP-" + str(uuid.uuid4())[:8].upper()
    face_id = str(uuid.uuid4())
    path = os.path.join(FACE_DIR, f"{face_id}.jpg")

    # 🔹 CAMERA CAPTURE
    cap = cv2.VideoCapture(0)
    start = time.time()
    frame = None

    while time.time() - start < 3:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Capturing face...", frame)
        cv2.waitKey(1)

    cap.release()
    cv2.destroyAllWindows()

    if frame is None:
        return jsonify({"msg": "Camera capture failed"})

    cv2.imwrite(path, frame)

    # 🔹 ENCODE NEW FACE
    img = face_recognition.load_image_file(path)
    enc = face_recognition.face_encodings(img)

    if not enc:
        os.remove(path)
        return jsonify({"msg": "No face detected"})

    new_encoding = enc[0]

    # DUPLICATE FACE CHECK (IMPORTANT)
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT employee_id, image_path FROM faces")
    faces = cur.fetchall()

    for f in faces:
        old_path = f["image_path"]

        if not old_path or not os.path.exists(old_path):
            continue

        old_img = face_recognition.load_image_file(old_path)
        old_enc = face_recognition.face_encodings(old_img)

        if not old_enc:
            continue

        match = face_recognition.compare_faces(
            [old_enc[0]],
            new_encoding,
            tolerance=0.45   # strict
        )

        if match[0]:
            os.remove(path)
            return jsonify({
                "msg": "Face already exists",
                "employee_id": f["employee_id"]
            })

    # 🔹 SAVE ONLY IF FACE IS NEW
    cur2 = db.cursor()
    cur2.execute(
        """INSERT INTO faces
        (face_id,user_id,employee_id,employee_name,image_path)
        VALUES(%s,%s,%s,%s,%s)""",
        (face_id, user_id, employee_id, employee_name, path)
    )
    db.commit()

    return jsonify({
        "msg": "Face saved successfully",
        "employee_id": employee_id,
        "employee_name": employee_name
    })




@face_bp.route("/delete_face_by_employee", methods=["POST"])
def delete_face_by_employee():
    token = request.headers.get("Authorization")
    admin_only(token)

    emp_id = request.json.get("employee_id", "").strip()
    if not emp_id:
        return jsonify({"msg": "Employee ID required"})

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "SELECT image_path FROM faces WHERE LOWER(employee_id)=LOWER(%s)",
        (emp_id,)
    )
    row = cur.fetchone()

    if not row:
        return jsonify({"msg": "Employee not found"})

    if row["image_path"] and os.path.exists(row["image_path"]):
        os.remove(row["image_path"])

    cur.execute(
        "DELETE FROM faces WHERE LOWER(employee_id)=LOWER(%s)",
        (emp_id,)
    )
    db.commit()

    return jsonify({"msg": f"Employee {emp_id} deleted"})
