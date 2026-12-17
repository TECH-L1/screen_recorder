#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
import threading
import time
from datetime import datetime
import pyautogui
import os
import sys

class ScreenRecorder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("HIKVision 기술팀 전용 Screen Recorder")
        self.root.geometry("450x350")
        self.root.resizable(False, False)
        
        # Recording variables
        self.is_recording = False
        self.is_paused = False
        self.video_writer = None
        self.fps = 20
        self.output_file = None
        self.recording_thread = None
        
        # Screen dimensions
        self.screen_size = pyautogui.size()
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title and Branding
        title_label = ttk.Label(main_frame, text="HIKVision 기술팀 전용", 
                               font=("Arial", 16, "bold"), foreground="#1f77b4")
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 5))
        
        subtitle_label = ttk.Label(main_frame, text="Screen Recorder", 
                                  font=("Arial", 14, "normal"))
        subtitle_label.grid(row=1, column=0, columnspan=2, pady=(0, 15))
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # FPS setting
        ttk.Label(settings_frame, text="FPS:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.fps_var = tk.StringVar(value="20")
        fps_spinbox = ttk.Spinbox(settings_frame, from_=10, to=60, width=10, 
                                 textvariable=self.fps_var)
        fps_spinbox.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Output file setting
        ttk.Label(settings_frame, text="Output:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.output_var = tk.StringVar()
        output_entry = ttk.Entry(settings_frame, textvariable=self.output_var, width=25)
        output_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        browse_btn = ttk.Button(settings_frame, text="Browse", command=self.browse_output_file)
        browse_btn.grid(row=1, column=2, padx=(5, 0), pady=2)
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.status_var = tk.StringVar(value="Ready to record")
        status_label = ttk.Label(status_frame, textvariable=self.status_var)
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.time_var = tk.StringVar(value="00:00:00")
        time_label = ttk.Label(status_frame, textvariable=self.time_var, font=("Courier", 12))
        time_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=4, column=0, columnspan=2, pady=(0, 10))
        
        self.record_btn = ttk.Button(control_frame, text="Start Recording", 
                                    command=self.toggle_recording)
        self.record_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.pause_btn = ttk.Button(control_frame, text="Pause", 
                                   command=self.toggle_pause, state="disabled")
        self.pause_btn.grid(row=0, column=1, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop", 
                                  command=self.stop_recording, state="disabled")
        self.stop_btn.grid(row=0, column=2, padx=(5, 0))
        
        # Info and branding labels
        info_text = "Screen size: {}x{}".format(self.screen_size[0], self.screen_size[1])
        info_label = ttk.Label(main_frame, text=info_text, font=("Arial", 9))
        info_label.grid(row=5, column=0, columnspan=2, pady=(0, 5))
        
        # Branding footer
        brand_label = ttk.Label(main_frame, text="© HIKVision Technology Team - Internal Use Only", 
                               font=("Arial", 8), foreground="#666666")
        brand_label.grid(row=6, column=0, columnspan=2, pady=(5, 0))
        
        # Set default output file
        self.set_default_output_file()
        
    def set_default_output_file(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_file = f"screen_recording_{timestamp}.mp4"
        self.output_var.set(os.path.join(os.getcwd(), default_file))
        
    def browse_output_file(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("AVI files", "*.avi")],
            title="Save recording as..."
        )
        if file_path:
            self.output_var.set(file_path)
    
    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        if not self.output_var.get():
            messagebox.showerror("Error", "Please specify an output file!")
            return
            
        try:
            self.fps = int(self.fps_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid FPS value!")
            return
        
        self.output_file = self.output_var.get()
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            self.output_file, 
            fourcc, 
            self.fps, 
            self.screen_size
        )
        
        if not self.video_writer.isOpened():
            messagebox.showerror("Error", "Failed to create video file!")
            return
        
        self.is_recording = True
        self.is_paused = False
        self.start_time = time.time()
        
        # Update UI
        self.record_btn.config(text="Recording...", state="disabled")
        self.pause_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        self.status_var.set("Recording...")
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        # Start timer update
        self.update_timer()
    
    def record_screen(self):
        while self.is_recording:
            if not self.is_paused:
                # Capture screen
                screenshot = pyautogui.screenshot()
                frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
                
                # Write frame
                if self.video_writer:
                    self.video_writer.write(frame)
            
            time.sleep(1.0 / self.fps)
    
    def toggle_pause(self):
        if self.is_recording:
            self.is_paused = not self.is_paused
            if self.is_paused:
                self.pause_btn.config(text="Resume")
                self.status_var.set("Paused")
            else:
                self.pause_btn.config(text="Pause")
                self.status_var.set("Recording...")
    
    def stop_recording(self):
        self.is_recording = False
        self.is_paused = False
        
        # Wait for recording thread to finish
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join()
        
        # Release video writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        # Update UI
        self.record_btn.config(text="Start Recording", state="normal")
        self.pause_btn.config(text="Pause", state="disabled")
        self.stop_btn.config(state="disabled")
        self.status_var.set("Recording saved!")
        
        messagebox.showinfo("Success", f"Recording saved to:\n{self.output_file}")
        
        # Set new default output file for next recording
        self.set_default_output_file()
    
    def update_timer(self):
        if self.is_recording:
            if not self.is_paused:
                elapsed = time.time() - self.start_time
                hours = int(elapsed // 3600)
                minutes = int((elapsed % 3600) // 60)
                seconds = int(elapsed % 60)
                self.time_var.set(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            
            self.root.after(1000, self.update_timer)
        else:
            self.time_var.set("00:00:00")
    
    def run(self):
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        if self.is_recording:
            if messagebox.askokcancel("Quit", "Recording is in progress. Stop recording and quit?"):
                self.stop_recording()
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    try:
        app = ScreenRecorder()
        app.run()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")
        sys.exit(1)