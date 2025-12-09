import cv2
import mediapipe as mp
from HandTrackingModule import HandDetector
import pyautogui as py
import numpy as np

detector = HandDetector()
capture = cv2.VideoCapture(0)
clocx, clocy, plocx, plocy = 0,0,0,0
smoothening = 7
frameR = 100

while True:
    success, img = capture.read()
    lmlist, img = detector.lmlist(img)

    if lmlist:
        fingers, img = detector.fingersUp(img,lmlist, draw=False)

        if(fingers == [0,1,0,0,0]):
            x1, y1 = lmlist[8][1:]
            cv2.rectangle(img, (frameR,frameR), (540,380), (255,0,255),3)
            cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
            posx = np.interp(x1, (frameR,640 - frameR), (0,1920))
            posy = np.interp(y1, (frameR,480 - frameR), (0,1080))
            clocx = plocx + (posx - plocx) / smoothening
            clocy = plocy + (posy - plocy) / smoothening
            py.moveTo(1920-clocx,clocy)
            plocx = clocx
            plocy = clocy

        elif(fingers == [0,1,1,0,0]):
            distance, img = detector.findDistance(8,12,lmlist,img,draw=False)

            if(distance<30):
                py.click()

    #cv2.imshow("Video Feed", img)
    #key = cv2.waitKey(1)
    #if(key == 27): 
    #    break

capture.release()
cv2.destroyAllWindows()