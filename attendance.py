from flask import Blueprint, jsonify, request
import cv2, face_recognition, jwt, os
from datetime import datetime
from db import get_db
from auth import SECRET

attendance_bp = Blueprint("attendance", __name__)

@attendance_bp.route("/scan_face_camera")
def scan_face_camera():
    try:
        jwt.decode(
            request.headers.get("Authorization"),
            SECRET,
            algorithms=["HS256"]
        )
    except:
        return jsonify({"status": "UNAUTHORIZED"})

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM faces")
    faces = cur.fetchall()

    known_enc, known_faces = [], []
    for f in faces:
        path = f["image_path"]
        if not path or not os.path.exists(path):
            print("SKIPPED MISSING FACE:", path)
            continue
        img = face_recognition.load_image_file(path)
        enc = face_recognition.face_encodings(img)
        if enc:
            known_enc.append(enc[0])
            known_faces.append(f)

    if not known_enc:
        return jsonify({"status": "NO_VALID_FACES"})

    cap = cv2.VideoCapture(0)
    matched = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        encs = face_recognition.face_encodings(rgb)

        for e in encs:
            matches = face_recognition.compare_faces(known_enc, e)
            if True in matches:
                matched = known_faces[matches.index(True)]
                break

        cv2.imshow("Scan Face | Press Q to Exit", frame)
        if matched or cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    if not matched:
        return jsonify({"status": "DENY"})

    now = datetime.now()
    try:
        cur.execute(
            "INSERT INTO attendance(face_id,date,time,status) VALUES(%s,%s,%s,'AUTHORIZED')",
            (matched["face_id"], now.date(), now)
        )
        db.commit()
    except:
        pass

    return jsonify({
        "status": "AUTHORIZED",
        "employee_id": matched["employee_id"],
        "employee_name": matched["employee_name"],
        "time": now.strftime("%H:%M:%S")
    })
