import customtkinter as ctk
import sqlite3
import json
import os
from tkinter import messagebox
from datetime import datetime

class Settings:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        self.settings_file = "settings.json"
        self.load_settings()
        
    def load_settings(self):
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, "r") as f:
                    self.settings = json.load(f)
            else:
                self.settings = {
                    "notifications": {
                        "enabled": True,
                        "sound": True,
                        "desktop": True
                    },
                    "theme": {
                        "mode": "dark",
                        "color": "#1f538d",
                        "accent": "#3a7ebf"
                    },
                    "focus": {
                        "auto_start": False,
                        "break_reminder": True,
                        "break_interval": 25
                    },
                    "backup": {
                        "enabled": True,
                        "frequency": "daily",
                        "last_backup": None
                    }
                }
                self.save_settings()
        except Exception as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to load settings: {str(e)}",
                icon="error"
            )
            self.settings = {}
    
    def save_settings(self):
        try:
            with open(self.settings_file, "w") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to save settings: {str(e)}",
                icon="error"
            )
    
    def create_settings_view(self):
        # Main container
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Settings",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Create tabs
        tabview = ctk.CTkTabview(container)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Notifications tab
        notifications_tab = tabview.add("Notifications")
        self.create_notifications_tab(notifications_tab)
        
        # Theme tab
        theme_tab = tabview.add("Theme")
        self.create_theme_tab(theme_tab)
        
        # Focus tab
        focus_tab = tabview.add("Focus")
        self.create_focus_tab(focus_tab)
        
        # Backup tab
        backup_tab = tabview.add("Backup")
        self.create_backup_tab(backup_tab)
    
    def create_notifications_tab(self, parent):
        # Notifications settings
        notifications_frame = ctk.CTkFrame(parent)
        notifications_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            notifications_frame,
            text="Notification Settings",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        # Enable notifications
        self.notifications_enabled = ctk.CTkSwitch(
            notifications_frame,
            text="Enable Notifications",
            command=self.toggle_notifications
        )
        self.notifications_enabled.pack(pady=5)
        self.notifications_enabled.select() if self.settings["notifications"]["enabled"] else self.notifications_enabled.deselect()
        
        # Sound notifications
        self.sound_enabled = ctk.CTkSwitch(
            notifications_frame,
            text="Sound Notifications",
            command=self.toggle_sound
        )
        self.sound_enabled.pack(pady=5)
        self.sound_enabled.select() if self.settings["notifications"]["sound"] else self.sound_enabled.deselect()
        
        # Desktop notifications
        self.desktop_enabled = ctk.CTkSwitch(
            notifications_frame,
            text="Desktop Notifications",
            command=self.toggle_desktop
        )
        self.desktop_enabled.pack(pady=5)
        self.desktop_enabled.select() if self.settings["notifications"]["desktop"] else self.desktop_enabled.deselect()
    
    def create_theme_tab(self, parent):
        # Theme settings
        theme_frame = ctk.CTkFrame(parent)
        theme_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            theme_frame,
            text="Theme Settings",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        # Dark mode
        self.dark_mode = ctk.CTkSwitch(
            theme_frame,
            text="Dark Mode",
            command=self.toggle_dark_mode
        )
        self.dark_mode.pack(pady=5)
        self.dark_mode.select() if self.settings["theme"]["mode"] == "dark" else self.dark_mode.deselect()
        
        # Theme color
        color_frame = ctk.CTkFrame(theme_frame)
        color_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(color_frame, text="Theme Color:").pack(side="left", padx=5)
        self.theme_color = ctk.CTkButton(
            color_frame,
            text="Choose Color",
            command=self.choose_theme_color
        )
        self.theme_color.pack(side="right", padx=5)
        
        # Accent color
        accent_frame = ctk.CTkFrame(theme_frame)
        accent_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(accent_frame, text="Accent Color:").pack(side="left", padx=5)
        self.accent_color = ctk.CTkButton(
            accent_frame,
            text="Choose Color",
            command=self.choose_accent_color
        )
        self.accent_color.pack(side="right", padx=5)
    
    def create_focus_tab(self, parent):
        # Focus settings
        focus_frame = ctk.CTkFrame(parent)
        focus_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            focus_frame,
            text="Focus Settings",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        # Auto-start focus mode
        self.auto_start = ctk.CTkSwitch(
            focus_frame,
            text="Auto-start Focus Mode",
            command=self.toggle_auto_start
        )
        self.auto_start.pack(pady=5)
        self.auto_start.select() if self.settings["focus"]["auto_start"] else self.auto_start.deselect()
        
        # Break reminder
        self.break_reminder = ctk.CTkSwitch(
            focus_frame,
            text="Break Reminder",
            command=self.toggle_break_reminder
        )
        self.break_reminder.pack(pady=5)
        self.break_reminder.select() if self.settings["focus"]["break_reminder"] else self.break_reminder.deselect()
        
        # Break interval
        interval_frame = ctk.CTkFrame(focus_frame)
        interval_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(interval_frame, text="Break Interval (minutes):").pack(side="left", padx=5)
        self.break_interval = ctk.CTkEntry(interval_frame)
        self.break_interval.pack(side="right", padx=5)
        self.break_interval.insert(0, str(self.settings["focus"]["break_interval"]))
        self.break_interval.bind("<KeyRelease>", self.update_break_interval)
    
    def create_backup_tab(self, parent):
        # Backup settings
        backup_frame = ctk.CTkFrame(parent)
        backup_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            backup_frame,
            text="Backup Settings",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        # Enable backup
        self.backup_enabled = ctk.CTkSwitch(
            backup_frame,
            text="Enable Automatic Backup",
            command=self.toggle_backup
        )
        self.backup_enabled.pack(pady=5)
        self.backup_enabled.select() if self.settings["backup"]["enabled"] else self.backup_enabled.deselect()
        
        # Backup frequency
        frequency_frame = ctk.CTkFrame(backup_frame)
        frequency_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(frequency_frame, text="Backup Frequency:").pack(side="left", padx=5)
        self.backup_frequency = ctk.CTkOptionMenu(
            frequency_frame,
            values=["daily", "weekly", "monthly"],
            command=self.update_backup_frequency
        )
        self.backup_frequency.pack(side="right", padx=5)
        self.backup_frequency.set(self.settings["backup"]["frequency"])
        
        # Last backup
        last_backup_frame = ctk.CTkFrame(backup_frame)
        last_backup_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(last_backup_frame, text="Last Backup:").pack(side="left", padx=5)
        self.last_backup_label = ctk.CTkLabel(
            last_backup_frame,
            text=self.settings["backup"]["last_backup"] or "Never"
        )
        self.last_backup_label.pack(side="right", padx=5)
        
        # Manual backup button
        self.backup_button = ctk.CTkButton(
            backup_frame,
            text="Create Backup Now",
            command=self.create_backup
        )
        self.backup_button.pack(pady=10)
    
    def toggle_notifications(self):
        self.settings["notifications"]["enabled"] = self.notifications_enabled.get()
        self.save_settings()
    
    def toggle_sound(self):
        self.settings["notifications"]["sound"] = self.sound_enabled.get()
        self.save_settings()
    
    def toggle_desktop(self):
        self.settings["notifications"]["desktop"] = self.desktop_enabled.get()
        self.save_settings()
    
    def toggle_dark_mode(self):
        self.settings["theme"]["mode"] = "dark" if self.dark_mode.get() else "light"
        self.save_settings()
    
    def choose_theme_color(self):
        color = ctk.colorchooser.askcolor(title="Choose Theme Color")[1]
        if color:
            self.settings["theme"]["color"] = color
            self.save_settings()
    
    def choose_accent_color(self):
        color = ctk.colorchooser.askcolor(title="Choose Accent Color")[1]
        if color:
            self.settings["theme"]["accent"] = color
            self.save_settings()
    
    def toggle_auto_start(self):
        self.settings["focus"]["auto_start"] = self.auto_start.get()
        self.save_settings()
    
    def toggle_break_reminder(self):
        self.settings["focus"]["break_reminder"] = self.break_reminder.get()
        self.save_settings()
    
    def update_break_interval(self, event=None):
        try:
            interval = int(self.break_interval.get())
            if interval > 0:
                self.settings["focus"]["break_interval"] = interval
                self.save_settings()
        except ValueError:
            pass
    
    def toggle_backup(self):
        self.settings["backup"]["enabled"] = self.backup_enabled.get()
        self.save_settings()
    
    def update_backup_frequency(self, choice):
        self.settings["backup"]["frequency"] = choice
        self.save_settings()
    
    def create_backup(self):
        try:
            # Create backup directory if it doesn't exist
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # Generate backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_dir, f"focus_backup_{timestamp}.db")
            
            # Copy database file
            self.conn.commit()
            self.conn.close()
            
            import shutil
            shutil.copy2("focus.db", backup_file)
            
            # Reopen database connection
            self.conn = sqlite3.connect("focus.db")
            self.cursor = self.conn.cursor()
            
            # Update last backup time
            self.settings["backup"]["last_backup"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_settings()
            self.last_backup_label.configure(text=self.settings["backup"]["last_backup"])
            
            ctk.CTkMessagebox(
                title="Success",
                message="Backup created successfully!",
                icon="info"
            )
            
        except Exception as e:
            ctk.CTkMessagebox(
                title="Error",
                message=f"Failed to create backup: {str(e)}",
                icon="error"
            )
    
    def export_data(self):
        # Implementation for data export will go here
        messagebox.showinfo("Info", "Data export feature coming soon!") 