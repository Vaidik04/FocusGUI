import customtkinter as ctk
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageTk
import os
from plyer import notification
import json
from dateutil import parser
import threading
import time

from tasks import TaskManager
from habits import HabitTracker
from focus_timer import FocusTimer
from analytics import Analytics
from settings import Settings
from desktop_customizer import DesktopCustomizer

class FocusApp:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Focus - Your Personal Growth Companion")
        self.window.geometry("1200x800")
        self.window.configure(fg_color="#1a1a1a")
        
        # Set theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Initialize database
        self.init_database()
        
        # Create main container
        self.main_container = ctk.CTkFrame(self.window, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color="#2a2a2a")
        self.content_frame.pack(side="right", fill="both", expand=True, padx=(20, 0))
        
        # Initialize modules
        self.task_manager = TaskManager(self.content_frame, self.conn)
        self.habit_tracker = HabitTracker(self.content_frame, self.conn)
        self.focus_timer = FocusTimer(self.content_frame, self.conn)
        self.analytics = Analytics(self.content_frame, self.conn)
        self.settings = Settings(self.content_frame, self.conn)
        self.desktop_customizer = DesktopCustomizer(self.content_frame, self.conn)
        
        # Initialize focus mode
        self.focus_mode_active = False
        
        # Show default view
        self.show_dashboard()
    
    def init_database(self):
        self.conn = sqlite3.connect('focus.db')
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                priority TEXT,
                status TEXT,
                created_at TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                frequency TEXT,
                streak INTEGER,
                last_completed TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS focus_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                duration INTEGER,
                task_id INTEGER,
                date TEXT,
                notes TEXT
            )
        ''')
        
        self.conn.commit()
    
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self.main_container, width=200, fg_color="#2a2a2a")
        sidebar.pack(side="left", fill="y", padx=(0, 20))
        
        # Logo
        logo_label = ctk.CTkLabel(sidebar, text="FOCUS", font=("Helvetica", 24, "bold"))
        logo_label.pack(pady=(20, 40))
        
        # Navigation buttons
        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Tasks", self.show_tasks),
            ("Habits", self.show_habits),
            ("Focus Timer", self.show_focus_timer),
            ("Desktop Customizer", self.show_desktop_customizer),
            ("Analytics", self.show_analytics),
            ("Settings", self.show_settings)
        ]
        
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                fg_color="transparent",
                hover_color="#3a3a3a",
                anchor="w",
                height=40
            )
            btn.pack(fill="x", padx=10, pady=5)
        
        # Focus Mode toggle
        self.focus_mode_var = ctk.BooleanVar(value=False)
        focus_mode_btn = ctk.CTkSwitch(
            sidebar,
            text="Focus Mode",
            variable=self.focus_mode_var,
            command=self.toggle_focus_mode
        )
        focus_mode_btn.pack(pady=20)
    
    def show_desktop_customizer(self):
        self.clear_content()
        self.desktop_customizer.create_customizer_view()
    
    def toggle_focus_mode(self):
        if self.focus_mode_var.get():
            self.enable_focus_mode()
        else:
            self.disable_focus_mode()
    
    def enable_focus_mode(self):
        self.focus_mode_active = True
        notification.notify(
            title="Focus Mode Enabled",
            message="Focus mode is now active.",
            timeout=5
        )
    
    def disable_focus_mode(self):
        self.focus_mode_active = False
        notification.notify(
            title="Focus Mode Disabled",
            message="Focus mode has been disabled.",
            timeout=5
        )
    
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        self.clear_content()
        
        # Welcome message
        welcome_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        welcome_frame.pack(fill="x", padx=20, pady=20)
        
        welcome_label = ctk.CTkLabel(
            welcome_frame,
            text="Welcome to Focus",
            font=("Helvetica", 28, "bold")
        )
        welcome_label.pack()
        
        # Stats cards
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        # Create stat cards
        self.create_stat_card(stats_frame, "Tasks Completed", self.get_completed_tasks_count(), 0)
        self.create_stat_card(stats_frame, "Focus Time", self.get_total_focus_time(), 1)
        self.create_stat_card(stats_frame, "Habit Streak", self.get_best_habit_streak(), 2)
        
        # Recent activity
        activity_frame = ctk.CTkFrame(self.content_frame)
        activity_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        activity_label = ctk.CTkLabel(
            activity_frame,
            text="Recent Activity",
            font=("Helvetica", 18, "bold")
        )
        activity_label.pack(pady=10)
        
        # Activity list
        activity_list = ctk.CTkTextbox(activity_frame, height=200)
        activity_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Load recent activity
        self.load_recent_activity(activity_list)
    
    def create_stat_card(self, parent, title, value, column):
        card = ctk.CTkFrame(parent, fg_color="#3a3a3a")
        card.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
        
        title_label = ctk.CTkLabel(card, text=title, font=("Helvetica", 14))
        title_label.pack(pady=(10, 5))
        
        value_label = ctk.CTkLabel(card, text=value, font=("Helvetica", 24, "bold"))
        value_label.pack(pady=(0, 10))
        
        return value_label
    
    def get_completed_tasks_count(self):
        try:
            self.cursor.execute('''
                SELECT COUNT(*) FROM tasks
                WHERE status = 'Completed'
            ''')
            return str(self.cursor.fetchone()[0] or 0)
        except sqlite3.Error:
            return "0"
    
    def get_total_focus_time(self):
        try:
            self.cursor.execute('''
                SELECT SUM(duration) FROM focus_sessions
                WHERE date >= date('now', '-7 days')
            ''')
            total_minutes = self.cursor.fetchone()[0] or 0
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return f"{hours}h {minutes}m"
        except sqlite3.Error:
            return "0h"
    
    def get_best_habit_streak(self):
        try:
            self.cursor.execute('''
                SELECT MAX(streak) FROM habits
            ''')
            return str(self.cursor.fetchone()[0] or 0)
        except sqlite3.Error:
            return "0"
    
    def load_recent_activity(self, activity_list):
        try:
            # Get recent tasks
            self.cursor.execute('''
                SELECT title, status, created_at
                FROM tasks
                ORDER BY created_at DESC
                LIMIT 5
            ''')
            tasks = self.cursor.fetchall()
            
            # Get recent focus sessions
            self.cursor.execute('''
                SELECT duration, date
                FROM focus_sessions
                ORDER BY date DESC
                LIMIT 5
            ''')
            sessions = self.cursor.fetchall()
            
            # Get recent habits
            self.cursor.execute('''
                SELECT name, last_completed
                FROM habits
                WHERE last_completed IS NOT NULL
                ORDER BY last_completed DESC
                LIMIT 5
            ''')
            habits = self.cursor.fetchall()
            
            # Format activity
            activity_text = ""
            
            if tasks:
                activity_text += "Recent Tasks:\n"
                for title, status, created_at in tasks:
                    activity_text += f"- {title} ({status}) - {created_at}\n"
                activity_text += "\n"
            
            if sessions:
                activity_text += "Recent Focus Sessions:\n"
                for duration, date in sessions:
                    activity_text += f"- {duration} minutes - {date}\n"
                activity_text += "\n"
            
            if habits:
                activity_text += "Recent Habit Completions:\n"
                for name, last_completed in habits:
                    activity_text += f"- {name} - {last_completed}\n"
            
            if not activity_text:
                activity_text = "No recent activity"
            
            activity_list.insert("1.0", activity_text)
            
        except sqlite3.Error:
            activity_list.insert("1.0", "Error loading activity")
    
    def show_tasks(self):
        self.clear_content()
        self.task_manager.create_task_view()
    
    def show_habits(self):
        self.clear_content()
        self.habit_tracker.create_habit_view()
    
    def show_focus_timer(self):
        self.clear_content()
        self.focus_timer.create_timer_view()
    
    def show_analytics(self):
        self.clear_content()
        self.analytics.create_analytics_view()
    
    def show_settings(self):
        self.clear_content()
        self.settings.create_settings_view()
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = FocusApp()
    app.run()
