import customtkinter as ctk
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta

class Analytics:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        
    def create_analytics_view(self):
        # Main container
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Analytics",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Time range selection
        range_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        range_frame.pack(side="right")
        
        ctk.CTkLabel(range_frame, text="Time Range:").pack(side="left", padx=5)
        self.range_var = ctk.StringVar(value="7d")
        ranges = [("7d", "7 Days"), ("30d", "30 Days"), ("90d", "90 Days")]
        
        for value, label in ranges:
            radio = ctk.CTkRadioButton(
                range_frame,
                text=label,
                variable=self.range_var,
                value=value,
                command=self.update_analytics
            )
            radio.pack(side="left", padx=5)
        
        # Stats cards
        stats_frame = ctk.CTkFrame(container, fg_color="transparent")
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        # Create stat cards
        self.create_stat_card(stats_frame, "Total Focus Time", self.get_total_focus_time(), 0)
        self.create_stat_card(stats_frame, "Average Session", self.get_avg_session_time(), 1)
        self.create_stat_card(stats_frame, "Tasks Completed", self.get_completed_tasks(), 2)
        self.create_stat_card(stats_frame, "Best Streak", self.get_best_streak(), 3)
        
        # Charts
        charts_frame = ctk.CTkFrame(container)
        charts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Focus time chart
        focus_chart_frame = ctk.CTkFrame(charts_frame)
        focus_chart_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(
            focus_chart_frame,
            text="Focus Time Trend",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        self.focus_fig, self.focus_ax = plt.subplots(figsize=(8, 4))
        self.focus_canvas = FigureCanvasTkAgg(self.focus_fig, master=focus_chart_frame)
        self.focus_canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Task completion chart
        task_chart_frame = ctk.CTkFrame(charts_frame)
        task_chart_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(
            task_chart_frame,
            text="Task Completion",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        self.task_fig, self.task_ax = plt.subplots(figsize=(8, 4))
        self.task_canvas = FigureCanvasTkAgg(self.task_fig, master=task_chart_frame)
        self.task_canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Update charts
        self.update_analytics()
    
    def create_stat_card(self, parent, title, value, column):
        card = ctk.CTkFrame(parent, fg_color="#3a3a3a")
        card.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
        
        title_label = ctk.CTkLabel(card, text=title, font=("Helvetica", 14))
        title_label.pack(pady=(10, 5))
        
        value_label = ctk.CTkLabel(card, text=value, font=("Helvetica", 24, "bold"))
        value_label.pack(pady=(0, 10))
        
        return value_label
    
    def get_total_focus_time(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT SUM(duration) FROM focus_sessions
                WHERE date >= date('now', ?)
            ''', (f"-{days} days",))
            total_minutes = self.cursor.fetchone()[0] or 0
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return f"{hours}h {minutes}m"
        except sqlite3.Error:
            return "0h"
    
    def get_avg_session_time(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT AVG(duration) FROM focus_sessions
                WHERE date >= date('now', ?)
            ''', (f"-{days} days",))
            avg_minutes = self.cursor.fetchone()[0] or 0
            return f"{int(avg_minutes)}m"
        except sqlite3.Error:
            return "0m"
    
    def get_completed_tasks(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT COUNT(*) FROM tasks
                WHERE status = 'Completed'
                AND created_at >= date('now', ?)
            ''', (f"-{days} days",))
            return str(self.cursor.fetchone()[0] or 0)
        except sqlite3.Error:
            return "0"
    
    def get_best_streak(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT MAX(streak) FROM habits
                WHERE last_completed >= date('now', ?)
            ''', (f"-{days} days",))
            return str(self.cursor.fetchone()[0] or 0)
        except sqlite3.Error:
            return "0"
    
    def update_analytics(self):
        # Update focus time chart
        self.update_focus_chart()
        
        # Update task completion chart
        self.update_task_chart()
    
    def update_focus_chart(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT date, SUM(duration) as total_duration
                FROM focus_sessions
                WHERE date >= date('now', ?)
                GROUP BY date
                ORDER BY date
            ''', (f"-{days} days",))
            
            results = self.cursor.fetchall()
            if not results:
                self.focus_ax.clear()
                self.focus_ax.text(0.5, 0.5, "No data available", ha="center", va="center")
                self.focus_canvas.draw()
                return
            
            dates = [row[0] for row in results]
            durations = [row[1] for row in results]
            
            self.focus_ax.clear()
            self.focus_ax.plot(dates, durations, marker="o")
            self.focus_ax.set_title("Daily Focus Time")
            self.focus_ax.set_xlabel("Date")
            self.focus_ax.set_ylabel("Minutes")
            self.focus_ax.tick_params(axis="x", rotation=45)
            self.focus_fig.tight_layout()
            self.focus_canvas.draw()
            
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to update focus chart: {str(e)}",
                icon="error"
            )
    
    def update_task_chart(self):
        try:
            days = int(self.range_var.get().replace("d", ""))
            self.cursor.execute('''
                SELECT date(created_at) as date, COUNT(*) as count
                FROM tasks
                WHERE status = 'Completed'
                AND created_at >= date('now', ?)
                GROUP BY date(created_at)
                ORDER BY date
            ''', (f"-{days} days",))
            
            results = self.cursor.fetchall()
            if not results:
                self.task_ax.clear()
                self.task_ax.text(0.5, 0.5, "No data available", ha="center", va="center")
                self.task_canvas.draw()
                return
            
            dates = [row[0] for row in results]
            counts = [row[1] for row in results]
            
            self.task_ax.clear()
            self.task_ax.bar(dates, counts)
            self.task_ax.set_title("Daily Task Completion")
            self.task_ax.set_xlabel("Date")
            self.task_ax.set_ylabel("Tasks Completed")
            self.task_ax.tick_params(axis="x", rotation=45)
            self.task_fig.tight_layout()
            self.task_canvas.draw()
            
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to update task chart: {str(e)}",
                icon="error"
            ) 