"""Webcam adapter for GazeGuide. Hardware is opened only inside main()."""
import argparse
import math
import multiprocessing
import time

from interaction import WinkDetector, CursorFilter, calibration_mapping

def run_cursor_overlay(radius=80, log_file="cursor_overlay_error.log"):
    try:
        # Import inside child process
        import sys as _sys
        import cv2 as _cv2
        import numpy as _np
        import pyautogui as _pyautogui
        from PyQt5 import QtWidgets as _QtWidgets, QtGui as _QtGui, QtCore as _QtCore

        class CursorOverlay(_QtWidgets.QWidget):
            def __init__(self, radius=30):
                super().__init__()
                self.radius = radius
                self.diameter = 2 * self.radius + 4
                self.setWindowFlags(
                    _QtCore.Qt.FramelessWindowHint |
                    _QtCore.Qt.WindowStaysOnTopHint |
                    _QtCore.Qt.Tool |
                    _QtCore.Qt.X11BypassWindowManagerHint
                )
                self.setAttribute(_QtCore.Qt.WA_TranslucentBackground)
                self.setAttribute(_QtCore.Qt.WA_NoSystemBackground)
                # Make overlay ignore mouse events so it does not intercept pointer/clicks
                self.setAttribute(_QtCore.Qt.WA_TransparentForMouseEvents)
                self.setFixedSize(self.diameter, self.diameter)

                self.label = _QtWidgets.QLabel(self)
                self.label.setGeometry(0, 0, self.diameter, self.diameter)

                self.timer = _QtCore.QTimer()
                self.timer.timeout.connect(self.update_position)
                self.timer.start(10)

            def update_position(self):
                x, y = _pyautogui.position()
                self.move(x - self.radius, y - self.radius)
                self.draw_circle()

            def draw_circle(self):
                img = _np.zeros((self.diameter, self.diameter, 4), dtype=_np.uint8)
                _cv2.circle(img, (self.radius + 2, self.radius + 2), max(1, self.radius - 5), (0, 255, 0, 255), 10)
                qimg = _QtGui.QImage(img.data, self.diameter, self.diameter, _QtGui.QImage.Format_RGBA8888)
                pixmap = _QtGui.QPixmap.fromImage(qimg)
                self.label.setPixmap(pixmap)

        app = _QtWidgets.QApplication(_sys.argv)
        overlay = CursorOverlay(radius=radius)
        overlay.show()
        _sys.exit(app.exec_())

    except Exception:
        # log exception trace for parent to inspect
        try:
            import traceback
            with open(log_file, "w", encoding="utf-8") as f:
                f.write("Cursor overlay crashed with exception:\n")
                traceback.print_exc(file=f)
        except Exception:
            pass
        raise


EYE_LANDMARKS = ((159,145,33,133),(386,374,362,263))


def observation(landmarks,w,h,np):
    def point(i):
        p=landmarks[i]
        return np.array([p.x*w,p.y*h,p.z*w],dtype=float)
    ratios=[]
    for up,down,left,right in EYE_LANDMARKS:
        vertical=np.linalg.norm(point(up)-point(down))
        horizontal=np.linalg.norm(point(left)-point(right))
        if horizontal<1e-6:
            return None
        ratios.append(float(vertical/horizontal))
    direction=-np.cross(point(454)-point(234),point(10)-point(152))
    norm=np.linalg.norm(direction)
    if not np.isfinite(direction).all() or norm<1e-6 or not all(math.isfinite(r) for r in ratios):
        return None
    direction/=norm
    if direction[2]<=.05:
        return None
    return ratios, direction


def screen_target(direction,width,height):
    yaw=math.degrees(math.atan2(direction[0],direction[2]))
    pitch=math.degrees(math.atan2(direction[1],direction[2]))
    x=round(width*(.5+yaw/40))
    y=round(height*(.5-pitch/20))
    return max(10,min(width-11,x)),max(10,min(height-11,y))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera",type=int,default=0)
    parser.add_argument("--no-overlay",action="store_true")
    args=parser.parse_args()
    import cv2
    import mediapipe as mp
    import numpy as np
    import pyautogui
    import threading
    stop=threading.Event()
    # Optional global shortcuts. Focused-window keys always work.
    toggle=threading.Event()
    keyboard=None
    hotkeys=[]
    try:
        import keyboard
        hotkeys.append(keyboard.add_hotkey("ctrl+shift+q",stop.set))
        hotkeys.append(keyboard.add_hotkey("f7",toggle.set,trigger_on_release=True))
    except Exception as exc:
        print("Global hotkeys unavailable; use P and Q in the camera window.",exc)
    width,height=pyautogui.size()
    pyautogui.PAUSE=0
    detector=WinkDetector()
    cursor=CursorFilter()
    enabled=False
    swapped=False
    calibrating=None
    samples=[]
    deadline=0.
    child=None
    cap=None
    try:
        cap=cv2.VideoCapture(args.camera)
        if not cap.isOpened():
            raise RuntimeError("Cannot open camera; check index and permissions")
        if not args.no_overlay:
            child=multiprocessing.get_context("spawn").Process(target=run_cursor_overlay,args=(80,),daemon=True)
            child.start()
        print("Starts paused. P/F7: enable or pause ALL pointer actions. L/R: calibrate wink mapping. M: swap. Q: quit.")
        with mp.solutions.face_mesh.FaceMesh(static_image_mode=False,max_num_faces=1,refine_landmarks=True,
                 min_detection_confidence=.45,min_tracking_confidence=.5) as mesh:
            while not stop.is_set():
                ok,frame=cap.read()
                now=time.monotonic()
                if toggle.is_set():
                    toggle.clear()
                    if calibrating is None:
                        enabled=not enabled
                    detector.reset()
                    cursor.reset()
                if not ok:
                    detector.reset()
                    cursor.reset()
                    if cv2.waitKey(20)&255==ord("q"):
                        break
                    time.sleep(.03)
                    continue
                h,w=frame.shape[:2]
                result=mesh.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
                now=time.monotonic()
                obs=None
                if result.multi_face_landmarks:
                    obs=observation(result.multi_face_landmarks[0].landmark,w,h,np)
                if calibrating is not None:
                    if obs:
                        samples.append(tuple(obs[0]))
                    if now>=deadline:
                        mapping=calibration_mapping(samples,calibrating)
                        if mapping is not None:
                            swapped=mapping
                            print("Calibration complete. Swapped:",swapped)
                        else:
                            print("Calibration inconclusive; previous mapping retained.")
                        calibrating=None
                        detector.reset()
                        cursor.reset()
                elif obs and enabled:
                    ratios,direction=obs
                    target=screen_target(direction,width,height)
                    # Freeze pointer during eyelid closure / a pending wink.
                    if min(ratios)>=detector.cfg.open_ratio and detector.candidate is None:
                        point=cursor.update(now,target,pyautogui.position())
                        if point is not None:
                            pyautogui.moveTo(*point)
                    else:
                        cursor.reset()
                    click=detector.update(now,*ratios,swapped=swapped)
                    if click:
                        pyautogui.click(button=click)
                else:
                    detector.reset()
                    cursor.reset()
                label=("CALIBRATING "+calibrating if calibrating else "ACTIVE" if enabled else "PAUSED")
                cv2.putText(frame,label+" | P/F7 pause | Q quit",(10,25),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,0) if enabled else (0,180,255),2)
                if obs:
                    cv2.putText(frame,f"Ratios {obs[0][0]:.2f} / {obs[0][1]:.2f} | swapped={swapped}",(10,52),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
                else:
                    cv2.putText(frame,"Tracking unavailable; actions blocked",(10,52),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,0,255),1)
                cv2.imshow("GazeGuide",frame)
                key=cv2.waitKey(1)&255
                if key==ord("q"):
                    break
                if key==ord("p") and calibrating is None:
                    enabled=not enabled
                    detector.reset()
                    cursor.reset()
                elif key==ord("m"):
                    swapped=not swapped
                    detector.reset()
                elif key in (ord("l"),ord("r")):
                    enabled=False
                    calibrating="left" if key==ord("l") else "right"
                    samples=[]
                    deadline=time.monotonic()+3.
                    detector.reset()
                    cursor.reset()
                    print("Wink the requested eye during the next three seconds:",calibrating)
    except pyautogui.FailSafeException:
        print("PyAutoGUI failsafe triggered; exiting.")
    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
        if child is not None:
            if child.is_alive():
                child.terminate()
            child.join(timeout=2.)
        if keyboard is not None:
            for hook in hotkeys:
                try:
                    keyboard.remove_hotkey(hook)
                except Exception:
                    pass


if __name__=="__main__":
    multiprocessing.freeze_support()
    main()
