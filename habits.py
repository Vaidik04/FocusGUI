import customtkinter as ctk
from datetime import datetime, timedelta
import sqlite3
from tkinter import messagebox

class HabitTracker:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        
    def create_habit_view(self):
        # Main container
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Habit Tracker",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Add habit button
        add_btn = ctk.CTkButton(
            header_frame,
            text="Add New Habit",
            command=self.show_add_habit_dialog,
            fg_color="#28a745",
            hover_color="#218838"
        )
        add_btn.pack(side="right")
        
        # Habit list
        self.habit_list = ctk.CTkScrollableFrame(container)
        self.habit_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Load habits
        self.load_habits()
    
    def show_add_habit_dialog(self):
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Add New Habit")
        dialog.geometry("400x400")
        
        # Habit name
        name_frame = ctk.CTkFrame(dialog)
        name_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(name_frame, text="Habit Name:").pack(side="left")
        name_entry = ctk.CTkEntry(name_frame)
        name_entry.pack(side="left", fill="x", expand=True, padx=5)
        
        # Frequency
        freq_frame = ctk.CTkFrame(dialog)
        freq_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(freq_frame, text="Frequency:").pack(side="left")
        freq_var = ctk.StringVar(value="Daily")
        frequencies = ["Daily", "Weekly", "Monthly"]
        
        for freq in frequencies:
            radio = ctk.CTkRadioButton(
                freq_frame,
                text=freq,
                variable=freq_var,
                value=freq
            )
            radio.pack(side="left", padx=5)
        
        def save_habit():
            name = name_entry.get()
            frequency = freq_var.get()
            
            if name:
                self.add_habit(name, frequency)
                dialog.destroy()
                self.load_habits()
            else:
                ctk.CTkMessagebox(
                    title="Error",
                    message="Please enter a habit name",
                    icon="warning"
                )
        
        # Save button
        save_btn = ctk.CTkButton(
            dialog,
            text="Save Habit",
            command=save_habit,
            fg_color="#28a745",
            hover_color="#218838"
        )
        save_btn.pack(pady=20)
    
    def add_habit(self, name, frequency):
        try:
            self.cursor.execute('''
                INSERT INTO habits (name, frequency, streak, last_completed)
                VALUES (?, ?, 0, NULL)
            ''', (name, frequency))
            self.conn.commit()
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to add habit: {str(e)}",
                icon="error"
            )
    
    def load_habits(self):
        # Clear existing habits
        for widget in self.habit_list.winfo_children():
            widget.destroy()
        
        try:
            # Get all habits
            self.cursor.execute('''
                SELECT id, name, frequency, streak, last_completed
                FROM habits
                ORDER BY name
            ''')
            habits = self.cursor.fetchall()
            
            for habit in habits:
                self.create_habit_card(habit)
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to load habits: {str(e)}",
                icon="error"
            )
    
    def create_habit_card(self, habit):
        id, name, frequency, streak, last_completed = habit
        
        # Habit card
        card = ctk.CTkFrame(self.habit_list)
        card.pack(fill="x", padx=5, pady=5)
        
        # Name and streak
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=5)
        
        name_label = ctk.CTkLabel(
            header_frame,
            text=name,
            font=("Helvetica", 16, "bold")
        )
        name_label.pack(side="left")
        
        streak_label = ctk.CTkLabel(
            header_frame,
            text=f"Streak: {streak}",
            font=("Helvetica", 12)
        )
        streak_label.pack(side="right")
        
        # Frequency
        freq_label = ctk.CTkLabel(
            card,
            text=f"Frequency: {frequency}"
        )
        freq_label.pack(fill="x", padx=10, pady=5)
        
        # Last completed
        if last_completed:
            last_label = ctk.CTkLabel(
                card,
                text=f"Last completed: {last_completed}"
            )
            last_label.pack(fill="x", padx=10, pady=5)
        
        # Actions
        actions_frame = ctk.CTkFrame(card, fg_color="transparent")
        actions_frame.pack(fill="x", padx=10, pady=5)
        
        complete_btn = ctk.CTkButton(
            actions_frame,
            text="Complete",
            command=lambda: self.complete_habit(id),
            fg_color="#28a745",
            hover_color="#218838"
        )
        complete_btn.pack(side="left", padx=5)
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="Delete",
            command=lambda: self.delete_habit(id),
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        delete_btn.pack(side="left", padx=5)
    
    def complete_habit(self, habit_id):
        try:
            # Get current streak and last completion
            self.cursor.execute('''
                SELECT streak, last_completed
                FROM habits
                WHERE id = ?
            ''', (habit_id,))
            current_streak, last_completed = self.cursor.fetchone()
            
            # Calculate new streak
            today = datetime.now().date()
            if last_completed:
                last_date = datetime.strptime(last_completed, "%Y-%m-%d").date()
                days_diff = (today - last_date).days
                
                if days_diff <= 1:  # Completed within 24 hours
                    new_streak = current_streak + 1
                else:  # Streak broken
                    new_streak = 1
            else:
                new_streak = 1
            
            # Update habit
            self.cursor.execute('''
                UPDATE habits
                SET streak = ?, last_completed = ?
                WHERE id = ?
            ''', (new_streak, today.strftime("%Y-%m-%d"), habit_id))
            self.conn.commit()
            
            # Reload habits
            self.load_habits()
            
            # Show success message
            ctk.CTkMessagebox(
                title="Success",
                message=f"Habit completed! New streak: {new_streak}",
                icon="info"
            )
            
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to complete habit: {str(e)}",
                icon="error"
            )
    
    def delete_habit(self, habit_id):
        try:
            self.cursor.execute('DELETE FROM habits WHERE id = ?', (habit_id,))
            self.conn.commit()
            self.load_habits()
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to delete habit: {str(e)}",
                icon="error"
            ) 