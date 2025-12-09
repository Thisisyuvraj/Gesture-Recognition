from flask import Flask, render_template, Response
import cv2
import numpy as np
import pyautogui as py
from HandTrackingModule import HandDetector
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

app = Flask(__name__)

cap = cv2.VideoCapture(0)
detector = HandDetector()

devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
minVol, maxVol, _ = volume.GetVolumeRange()

plocx, plocy = 0, 0
smooth = 5
frameR = 100

def generate_frames():
    global plocx, plocy

    while True:
        success, img = cap.read()
        if not success:
            break

        lmlist, img = detector.lmlist(img)
        if lmlist:

            fingers, img = detector.fingersUp(img, lmlist, draw=False)

            if fingers == [0, 1, 0, 0, 0]:
                x1, y1 = lmlist[8][1:]

                cv2.circle(img, (x1, y1), 12, (255, 0, 255), cv2.FILLED)

                posx = np.interp(x1, (frameR, 640 - frameR), (0, 1920))
                posy = np.interp(y1, (frameR, 480 - frameR), (0, 1080))

                clocx = plocx + (posx - plocx) / smooth
                clocy = plocy + (posy - plocy) / smooth

                py.moveTo(1920-clocx, clocy)

                plocx, plocy = clocx, clocy

            if fingers == [0, 1, 1, 0, 0]:
                dist, _ = detector.findDistance(8, 12, lmlist, img)
                if dist < 30:
                    py.click()

            if fingers == [0, 0, 0, 0, 0]:
                py.scroll(-50)

            if fingers == [1, 1, 1, 1, 1]:
                py.scroll(50)

            if fingers == [1, 1, 0, 0, 0]:
                length, img = detector.findDistance(4, 8, lmlist, img)
                vol = np.interp(length, (20, 200), (minVol, maxVol))
                volume.SetMasterVolumeLevel(vol, None)

                cv2.putText(img, f"Vol: {int(np.interp(length,(20,200),(0,100)))}%",(50, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

        ret, buffer = cv2.imencode(".jpg", img)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),mimetype="multipart/x-mixed-replace; boundary=frame")

import atexit
@atexit.register
def close_camera():
    if cap.isOpened():
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app.run(debug=False)