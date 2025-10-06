import customtkinter as ctk
from datetime import datetime, timedelta
import sqlite3
import threading
import time
from plyer import notification

class FocusTimer:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        self.running = False
        self.remaining_time = 0
        self.timer_thread = None
        self.current_task = None
        
    def create_timer_view(self):
        # Main container
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Focus Timer",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Timer display
        timer_frame = ctk.CTkFrame(container)
        timer_frame.pack(fill="x", padx=10, pady=20)
        
        self.time_label = ctk.CTkLabel(
            timer_frame,
            text="25:00",
            font=("Helvetica", 48, "bold")
        )
        self.time_label.pack(pady=20)
        
        # Controls
        controls_frame = ctk.CTkFrame(container, fg_color="transparent")
        controls_frame.pack(fill="x", padx=10, pady=10)
        
        # Preset times
        presets_frame = ctk.CTkFrame(controls_frame)
        presets_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(presets_frame, text="Preset Times:").pack(side="left", padx=5)
        
        presets = [("25m", 25), ("45m", 45), ("60m", 60), ("90m", 90)]
        for label, minutes in presets:
            btn = ctk.CTkButton(
                presets_frame,
                text=label,
                command=lambda m=minutes: self.set_time(m),
                fg_color="#007AFF",
                hover_color="#0056b3"
            )
            btn.pack(side="left", padx=5)
        
        # Custom time
        custom_frame = ctk.CTkFrame(controls_frame)
        custom_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(custom_frame, text="Custom Time (minutes):").pack(side="left", padx=5)
        self.custom_time_entry = ctk.CTkEntry(custom_frame, width=100)
        self.custom_time_entry.pack(side="left", padx=5)
        
        set_custom_btn = ctk.CTkButton(
            custom_frame,
            text="Set",
            command=self.set_custom_time,
            fg_color="#007AFF",
            hover_color="#0056b3"
        )
        set_custom_btn.pack(side="left", padx=5)
        
        # Timer controls
        timer_controls = ctk.CTkFrame(controls_frame)
        timer_controls.pack(fill="x", pady=10)
        
        self.start_btn = ctk.CTkButton(
            timer_controls,
            text="Start",
            command=self.start_timer,
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.start_btn.pack(side="left", padx=5)
        
        self.pause_btn = ctk.CTkButton(
            timer_controls,
            text="Pause",
            command=self.pause_timer,
            fg_color="#ffc107",
            hover_color="#e0a800",
            state="disabled"
        )
        self.pause_btn.pack(side="left", padx=5)
        
        self.reset_btn = ctk.CTkButton(
            timer_controls,
            text="Reset",
            command=self.reset_timer,
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        self.reset_btn.pack(side="left", padx=5)
        
        # Task selection
        task_frame = ctk.CTkFrame(container)
        task_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(task_frame, text="Associated Task:").pack(side="left", padx=5)
        self.task_var = ctk.StringVar(value="None")
        self.task_menu = ctk.CTkOptionMenu(
            task_frame,
            values=["None"] + self.get_pending_tasks(),
            variable=self.task_var
        )
        self.task_menu.pack(side="left", fill="x", expand=True, padx=5)
        
        # Notes
        notes_frame = ctk.CTkFrame(container)
        notes_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(notes_frame, text="Notes:").pack(side="left", padx=5)
        self.notes_text = ctk.CTkTextbox(notes_frame, height=100)
        self.notes_text.pack(side="left", fill="x", expand=True, padx=5)
    
    def get_pending_tasks(self):
        try:
            self.cursor.execute('''
                SELECT title FROM tasks
                WHERE status = 'Pending'
                ORDER BY title
            ''')
            return [task[0] for task in self.cursor.fetchall()]
        except sqlite3.Error:
            return []
    
    def set_time(self, minutes):
        self.remaining_time = minutes * 60
        self.update_display()
    
    def set_custom_time(self):
        try:
            minutes = int(self.custom_time_entry.get())
            if minutes > 0:
                self.set_time(minutes)
            else:
                ctk.CTkMessagebox(
                    title="Error",
                    message="Please enter a positive number",
                    icon="warning"
                )
        except ValueError:
            ctk.CTkMessagebox(
                title="Error",
                message="Please enter a valid number",
                icon="warning"
            )
    
    def start_timer(self):
        if not self.running:
            self.running = True
            self.start_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal")
            self.reset_btn.configure(state="disabled")
            
            # Start timer thread
            self.timer_thread = threading.Thread(target=self.timer_loop, daemon=True)
            self.timer_thread.start()
            
            # Show notification
            notification.notify(
                title="Focus Timer Started",
                message="Time to focus!",
                timeout=5
            )
    
    def pause_timer(self):
        if self.running:
            self.running = False
            self.start_btn.configure(state="normal")
            self.pause_btn.configure(state="disabled")
            self.reset_btn.configure(state="normal")
            
            # Show notification
            notification.notify(
                title="Focus Timer Paused",
                message="Timer paused. Take a break!",
                timeout=5
            )
    
    def reset_timer(self):
        self.running = False
        self.remaining_time = 25 * 60  # Reset to 25 minutes
        self.update_display()
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.reset_btn.configure(state="normal")
    
    def timer_loop(self):
        while self.running and self.remaining_time > 0:
            time.sleep(1)
            self.remaining_time -= 1
            self.update_display()
        
        if self.remaining_time <= 0:
            self.timer_complete()
    
    def update_display(self):
        minutes = self.remaining_time // 60
        seconds = self.remaining_time % 60
        self.time_label.configure(text=f"{minutes:02d}:{seconds:02d}")
    
    def timer_complete(self):
        self.running = False
        self.remaining_time = 0
        self.update_display()
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.reset_btn.configure(state="normal")
        
        # Save session
        self.save_session()
        
        # Show notification
        notification.notify(
            title="Focus Session Complete",
            message="Great job! Time for a break.",
            timeout=5
        )
    
    def save_session(self):
        try:
            # Get task ID if task is selected
            task_id = None
            if self.task_var.get() != "None":
                self.cursor.execute('''
                    SELECT id FROM tasks
                    WHERE title = ?
                ''', (self.task_var.get(),))
                result = self.cursor.fetchone()
                if result:
                    task_id = result[0]
            
            # Get notes
            notes = self.notes_text.get("1.0", "end-1c")
            
            # Save session
            self.cursor.execute('''
                INSERT INTO focus_sessions (duration, task_id, date, notes)
                VALUES (?, ?, ?, ?)
            ''', (
                (25 * 60 - self.remaining_time) // 60,  # Duration in minutes
                task_id,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                notes
            ))
            self.conn.commit()
            
            # Clear notes
            self.notes_text.delete("1.0", "end")
            
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to save session: {str(e)}",
                icon="error"
            ) 