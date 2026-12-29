import tkinter as tk # for GUI
from datetime import datetime
import cv2           #camera
import numpy as np   #處數字陣列
from PIL import Image, ImageTk #處理圖片物件

import motion      # 借用 motion.py


class App:
    def __init__(self, root): #把__init__交給self : self as a box
        self.root = root
        root.title("動態偵測監控")

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("無法開啟鏡頭")

        ret, frame = self.cap.read()
        self.avg = cv2.blur(frame, (5, 5)) #模糊
        self.avg_float = np.float32(self.avg) #轉成小數格式，另存一份
        self.detect = False

        #當作顯示影片的畫布
        self.video_label = tk.Label(root) #顯示畫面
        self.video_label.pack(padx=10, pady=10) #放進視窗
        
        #按鈕
        btn = tk.Frame(root)  #容器
        btn.pack(side=tk.BOTTOM,fill=tk.X,pady=5)
        ctrl=tk.Frame(btn) #容器
        ctrl.pack(side=tk.LEFT,padx=10)
        tk.Button(ctrl, text="開始偵測", width=10, command=self.start).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="停止偵測", width=10, command=self.stop).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="離開", width=10, command=self.quit).pack(side=tk.LEFT, padx=5)
        self.status = tk.Label(ctrl, text="狀態：未偵測")
        self.status.pack(side=tk.LEFT, padx=10)

        # 底部右：記錄清單
        self.listbox = tk.Listbox(btn, width=30, height=4) #時間紀錄
        self.listbox.pack(side=tk.RIGHT, padx=10)

        # 影像區：吃掉剩下的空間
        self.video_label = tk.Label(root, bg="black")
        self.video_label.pack(fill=tk.BOTH, expand=True)

        root.minsize(480, 360)               # 視窗最小尺寸
        root.geometry("800x640")             # 初始大小

        root.protocol("WM_DELETE_WINDOW", self.quit) 
        self.update_frame()

    def start(self):
        self.detect = True
        self.status.config(text="狀態：偵測中", fg="green")

    def stop(self):
        self.detect = False
        self.status.config(text="狀態：未偵測", fg="black")

    def quit(self):
        self.cap.release()
        self.root.destroy()

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            # 呼叫 motion.py 的函式
            contours, self.avg = motion.MoveDetection(frame, self.avg, self.avg_float)
            now=datetime.now()
            t_time=now.strftime("%Y-%m-%d %H:%M:%S")
            cv2.putText(frame, t_time, (400, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            if self.detect and contours:
                text = motion.Time(frame)           
                if text:
                    self.listbox.insert(0, text)
                    self.listbox.yview_moveto(1)
                cv2.drawContours(frame, contours, -1, (0, 255, 255), 2)
                cv2.putText(frame, "Warning!", (30, 80),
                            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 2)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) #BGR to RGB
            img = Image.fromarray(rgb) # numpy -> PIL 

            # 取得影像區目前可用的大小
            box_w = self.video_label.winfo_width()
            box_h = self.video_label.winfo_height()
            if box_w > 1 and box_h > 1:
                scale = min(box_w / img.width, box_h / img.height)   # 取較小的比例 = 等比例
                new_size = (max(1, int(img.width * scale)),
                            max(1, int(img.height * scale)))
                img = img.resize(new_size) #PIL縮放

            photo = ImageTk.PhotoImage(img) #PIL -> Tkinter
            self.video_label.config(image=photo) #input to Lable
            self.video_label.image = photo #save it

        self.root.after(30, self.update_frame)


if __name__ == "__main__":
    root = tk.Tk() #主視窗
    App(root) 
    root.mainloop() #keep going