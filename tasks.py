import customtkinter as ctk
from datetime import datetime
import sqlite3
from tkinter import messagebox

class TaskManager:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        
    def create_task_view(self):
        # Main container
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Task Management",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Add task button
        add_btn = ctk.CTkButton(
            header_frame,
            text="Add New Task",
            command=self.show_add_task_dialog,
            fg_color="#28a745",
            hover_color="#218838"
        )
        add_btn.pack(side="right")
        
        # Task list
        self.task_list = ctk.CTkScrollableFrame(container)
        self.task_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Load tasks
        self.load_tasks()
    
    def show_add_task_dialog(self):
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Add New Task")
        dialog.geometry("400x500")
        
        # Task title
        title_frame = ctk.CTkFrame(dialog)
        title_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(title_frame, text="Title:").pack(side="left")
        title_entry = ctk.CTkEntry(title_frame)
        title_entry.pack(side="left", fill="x", expand=True, padx=5)
        
        # Description
        desc_frame = ctk.CTkFrame(dialog)
        desc_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(desc_frame, text="Description:").pack(side="left")
        desc_text = ctk.CTkTextbox(desc_frame, height=100)
        desc_text.pack(side="left", fill="x", expand=True, padx=5)
        
        # Due date
        due_frame = ctk.CTkFrame(dialog)
        due_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(due_frame, text="Due Date:").pack(side="left")
        due_entry = ctk.CTkEntry(due_frame)
        due_entry.pack(side="left", fill="x", expand=True, padx=5)
        
        # Priority
        priority_frame = ctk.CTkFrame(dialog)
        priority_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(priority_frame, text="Priority:").pack(side="left")
        priority_var = ctk.StringVar(value="Medium")
        priorities = ["Low", "Medium", "High"]
        
        for priority in priorities:
            radio = ctk.CTkRadioButton(
                priority_frame,
                text=priority,
                variable=priority_var,
                value=priority
            )
            radio.pack(side="left", padx=5)
        
        def save_task():
            title = title_entry.get()
            description = desc_text.get("1.0", "end-1c")
            due_date = due_entry.get()
            priority = priority_var.get()
            
            if title:
                self.add_task(title, description, due_date, priority)
                dialog.destroy()
                self.load_tasks()
            else:
                ctk.CTkMessagebox(
                    title="Error",
                    message="Please enter a task title",
                    icon="warning"
                )
        
        # Save button
        save_btn = ctk.CTkButton(
            dialog,
            text="Save Task",
            command=save_task,
            fg_color="#28a745",
            hover_color="#218838"
        )
        save_btn.pack(pady=20)
    
    def add_task(self, title, description, due_date, priority):
        try:
            self.cursor.execute('''
                INSERT INTO tasks (title, description, due_date, priority, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, description, due_date, priority, "Pending", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to add task: {str(e)}",
                icon="error"
            )
    
    def load_tasks(self):
        # Clear existing tasks
        for widget in self.task_list.winfo_children():
            widget.destroy()
        
        try:
            # Get all tasks
            self.cursor.execute('''
                SELECT id, title, description, due_date, priority, status, created_at
                FROM tasks
                ORDER BY created_at DESC
            ''')
            tasks = self.cursor.fetchall()
            
            for task in tasks:
                self.create_task_card(task)
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to load tasks: {str(e)}",
                icon="error"
            )
    
    def create_task_card(self, task):
        id, title, description, due_date, priority, status, created_at = task
        
        # Task card
        card = ctk.CTkFrame(self.task_list)
        card.pack(fill="x", padx=5, pady=5)
        
        # Title and status
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=5)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text=title,
            font=("Helvetica", 16, "bold")
        )
        title_label.pack(side="left")
        
        status_label = ctk.CTkLabel(
            header_frame,
            text=status,
            font=("Helvetica", 12)
        )
        status_label.pack(side="right")
        
        # Description
        if description:
            desc_label = ctk.CTkLabel(
                card,
                text=description,
                wraplength=400
            )
            desc_label.pack(fill="x", padx=10, pady=5)
        
        # Details
        details_frame = ctk.CTkFrame(card, fg_color="transparent")
        details_frame.pack(fill="x", padx=10, pady=5)
        
        if due_date:
            due_label = ctk.CTkLabel(
                details_frame,
                text=f"Due: {due_date}"
            )
            due_label.pack(side="left", padx=5)
        
        priority_label = ctk.CTkLabel(
            details_frame,
            text=f"Priority: {priority}"
        )
        priority_label.pack(side="left", padx=5)
        
        # Actions
        actions_frame = ctk.CTkFrame(card, fg_color="transparent")
        actions_frame.pack(fill="x", padx=10, pady=5)
        
        if status == "Pending":
            complete_btn = ctk.CTkButton(
                actions_frame,
                text="Complete",
                command=lambda: self.complete_task(id),
                fg_color="#28a745",
                hover_color="#218838"
            )
            complete_btn.pack(side="left", padx=5)
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="Delete",
            command=lambda: this.delete_task(id),
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        delete_btn.pack(side="left", padx=5)
    
    def complete_task(self, task_id):
        try:
            self.cursor.execute('''
                UPDATE tasks
                SET status = 'Completed'
                WHERE id = ?
            ''', (task_id,))
            self.conn.commit()
            self.load_tasks()
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to complete task: {str(e)}",
                icon="error"
            )
    
    def delete_task(self, task_id):
        try:
            self.cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            self.conn.commit()
            self.load_tasks()
        except sqlite3.Error as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to delete task: {str(e)}",
                icon="error"
            ) 