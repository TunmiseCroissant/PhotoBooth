import numpy as np

from flask import Flask, render_template, Response, request, jsonify
import cv2, time, os
from datetime import datetime
import filters
import stickers
from urllib.parse import urlparse
import gallery


final = None
stickers_state = []


currentSticker = {
    "name": None,   # filename
    "x": 50,
    "y": 50,
    "scale": 1.0
}


app = Flask(__name__)


cap = cv2.VideoCapture(1)
currentFilter = ["clear", (0, 0, 0), 0.0]

@app.route("/sync_stickers", methods=["POST"])
def sync_stickers():
    global stickers_state
    stickers_state = request.json["stickers"]
    return jsonify(ok=True)

def generate_frames():
    global final

    while True:
        success, frame = cap.read()
        if not success:
            break


        flipframe = cv2.flip(frame, 1)
        blended = filters.BLEND_MODES[currentFilter[0]](flipframe, currentFilter[1], currentFilter[2])
        final = blended


        _, buffer = cv2.imencode('.jpg', blended)
        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n'
            + frame_bytes +
            b'\r\n'
        )

@app.route('/')
def index():
    return render_template("booth.html")

@app.route("/gallery")
def gallery():
    grouped = gallery.getPhotos()
    return render_template("gallery.html", grouped=grouped)

@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )



@app.route('/capture', methods=['POST'])

def capture():
    global final
    success, frame = cap.read()
    if not success:
        return jsonify(error="Camera failed"), 500
    

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"photo_{timestamp}.jpg"

    for s in stickers_state:
        path = urlparse(s["src"]).path

        # SECURITY: only allow stickers
        if not path.startswith("/static/stickers/"):
            continue

        path = path.lstrip("/")  # static/stickers/file.png
        sticker_img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if sticker_img is None:
            continue

        sticker_img = cv2.resize(
            sticker_img,
            (int(s["width"]), int(s["height"]))
        )

        final = stickers.overlay_sticker(
            final,
            sticker_img,
            int(s["x"]),
            int(s["y"])
        )


    filepath = f"static/photos/{filename}"
    cv2.imwrite(filepath, final)

    print(f"Saved {filename}") 

    return jsonify(filename=filename)

@app.route("/set_filter", methods=["POST"])
def set_filter():
    data = request.json

    r = int(data["r"])
    g = int(data["g"])
    b = int(data["b"])
    alpha = float(data["alpha"])

    currentFilter[0] = data["filter"]
    currentFilter[1] = (b, g, r) 
    currentFilter[2] = alpha

    return jsonify(success=True)


@app.route("/filters")
def get_filters():
    return jsonify(list(filters.BLEND_MODES.keys()))


@app.route("/set_sticker", methods=["POST"])
def set_sticker():
    data = request.json

    # ADD NEW STICKER
    if "name" in data:
        sticker = {
            "id": int(time.time() * 1000),
            "name": data["name"],
            "x": data.get("x", 100),
            "y": data.get("y", 100),
            "scale": data.get("scale", 0.5),
            "opacity": 1.0
        }
        stickers_state.append(sticker)
        return jsonify(success=True, id=sticker["id"])

    # UPDATE EXISTING STICKER
    if "id" in data:
        for s in stickers_state:
            if s["id"] == data["id"]:
                s["x"] = data.get("x", s["x"])
                s["y"] = data.get("y", s["y"])
                s["scale"] = data.get("scale", s["scale"])
                s["opacity"] = data.get("opacity", s["opacity"])
                break

    return jsonify(success=True)



@app.route("/stickers")
def get_stickers():
    files = []

    for f in os.listdir("static/stickers"):
        if f.lower().endswith(".png") and not f.startswith("."):
            files.append(f)

    return jsonify(files)


if __name__ == "__main__":
    app.run(debug=True)