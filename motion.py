import cv2
import numpy as np
from datetime import datetime
import os
from cleanup import cleanup


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "time_record.txt")
SNAP_DIR = os.path.join(BASE_DIR, "photosnap")
time_record=[]

def photosnap(frame, now) -> None:
    os.makedirs(SNAP_DIR, exist_ok=True)   # 資料夾不存在就建立，存在不會報錯
    img = frame.copy()                     # 複製一份，不要把時間字寫到原本的畫面
    text = now.strftime("%Y-%m-%d %H:%M:%S")

    # 算出文字大小，才能對齊右下角
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale, thickness = 0.7, 2
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    h, w = img.shape[:2]
    x = w - tw - 10                        # 距離右邊 10 像素
    y = h - 10                             # 距離下邊 10 像素

    cv2.putText(img, text, (x, y), font, scale, (0, 0, 0), thickness, cv2.LINE_AA)

    filename = now.strftime("%Y%m%d_%H%M%S") + ".jpg"
    cv2.imwrite(os.path.join(SNAP_DIR, filename), img)


def Time(frame) -> str | None:
    global time_record
    now = datetime.now()
    if not time_record or (now - time_record[-1]).total_seconds() >= 120:
        time_record.append(now)
        text = now.strftime("%Y-%m-%d %H:%M:%S")
        photosnap(frame,now)
        with open(LOG_FILE, "a", encoding="utf-8") as f:   # "a" = 附加在檔案尾端
            f.write(now.strftime("%Y-%m-%d %H:%M:%S") + "\n")
        cleanup()
        return text
    return None

def MoveDetection(frame,avg,avg_float):  #(frame,int,float)
    blur=cv2.blur(frame,(5,5)) #now 模糊
    diff=cv2.absdiff(avg,blur) #差異
    gray=cv2.cvtColor(diff,cv2.COLOR_BGR2GRAY) #灰階
    r,thresh=cv2.threshold(gray,50,255,cv2.THRESH_BINARY) #二值化
    kernel=np.ones((5,5),np.uint8) #開閉運算
    thresh=cv2.morphologyEx(thresh,cv2.MORPH_OPEN,kernel)
    thresh=cv2.morphologyEx(thresh,cv2.MORPH_CLOSE,kernel)
    contours,r1=cv2.findContours(thresh,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE) 
    cv2.accumulateWeighted(blur,avg_float,0.05) #緩慢更新
    avg=cv2.convertScaleAbs(avg_float) #turn to int
    contours = [c for c in contours if cv2.contourArea(c) > 2000]
    return contours,avg
