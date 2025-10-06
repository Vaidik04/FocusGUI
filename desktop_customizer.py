import customtkinter as ctk
import os
import win32gui
import win32con
import win32api
from PIL import Image, ImageTk, ImageEnhance
import json
from tkinter import filedialog, messagebox, colorchooser
import ctypes
from ctypes import wintypes
import threading
import time
import requests
from io import BytesIO
import random
import webbrowser
from datetime import datetime

class DesktopCustomizer:
    def __init__(self, parent_frame, db_connection):
        self.parent = parent_frame
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        self.settings_file = "desktop_settings.json"
        self.load_settings()
        
        # Initialize Windows API constants
        self.SPIF_UPDATEINIFILE = 0x01
        self.SPIF_SENDCHANGE = 0x02
        self.SPIF_SENDWININICHANGE = 0x02
        self.SPI_SETDESKWALLPAPER = 0x0014
        
        # Unsplash API (you'll need to replace with your own API key)
        self.unsplash_api_key = "YOUR_UNSPLASH_API_KEY"
        self.unsplash_base_url = "https://api.unsplash.com"
        
    def load_settings(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r") as f:
                    self.settings = json.load(f)
            except json.JSONDecodeError:
                self.settings = {
                    "wallpaper_path": "",
                    "wallpaper_style": "fill",
                    "theme_color": "#1a1a1a",
                    "accent_color": "#007AFF",
                    "font_size": 12,
                    "dark_mode": True,
                    "auto_change_wallpaper": False,
                    "change_interval": 3600,
                    "wallpaper_categories": [],
                    "image_effects": {
                        "brightness": 1.0,
                        "contrast": 1.0,
                        "saturation": 1.0,
                        "blur": 0
                    },
                    "custom_overlay": {
                        "enabled": False,
                        "color": "#000000",
                        "opacity": 0.0
                    },
                    "clock_overlay": {
                        "enabled": False,
                        "position": "bottom-right",
                        "color": "#ffffff",
                        "font_size": 24
                    }
                }
        else:
            self.settings = {
                "wallpaper_path": "",
                "wallpaper_style": "fill",
                "theme_color": "#1a1a1a",
                "accent_color": "#007AFF",
                "font_size": 12,
                "dark_mode": True,
                "auto_change_wallpaper": False,
                "change_interval": 3600,
                "wallpaper_categories": [],
                "image_effects": {
                    "brightness": 1.0,
                    "contrast": 1.0,
                    "saturation": 1.0,
                    "blur": 0
                },
                "custom_overlay": {
                    "enabled": False,
                    "color": "#000000",
                    "opacity": 0.0
                },
                "clock_overlay": {
                    "enabled": False,
                    "position": "bottom-right",
                    "color": "#ffffff",
                    "font_size": 24
                }
            }
            self.save_settings()
    
    def save_settings(self):
        try:
            with open(self.settings_file, "w") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def create_customizer_view(self):
        # Main container with gradient background
        container = ctk.CTkFrame(self.parent)
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create tabs for different sections
        tabview = ctk.CTkTabview(container)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Wallpaper tab
        wallpaper_tab = tabview.add("Wallpaper")
        self.create_wallpaper_tab(wallpaper_tab)
        
        # Effects tab
        effects_tab = tabview.add("Effects")
        self.create_effects_tab(effects_tab)
        
        # Overlays tab
        overlays_tab = tabview.add("Overlays")
        self.create_overlays_tab(overlays_tab)
        
        # Theme tab
        theme_tab = tabview.add("Theme")
        self.create_theme_tab(theme_tab)
        
        # Auto-change tab
        auto_change_tab = tabview.add("Auto-Change")
        self.create_auto_change_tab(auto_change_tab)
    
    def create_wallpaper_tab(self, parent):
        # Wallpaper section with modern design
        wallpaper_frame = ctk.CTkFrame(parent)
        wallpaper_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header with gradient
        header_frame = ctk.CTkFrame(wallpaper_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Desktop Wallpaper",
            font=("Helvetica", 24, "bold")
        ).pack(side="left")
        
        # Preview section with shadow effect
        preview_frame = ctk.CTkFrame(wallpaper_frame, fg_color="#2a2a2a")
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.preview_label = ctk.CTkLabel(preview_frame, text="No wallpaper selected")
        self.preview_label.pack(pady=10)
        
        # Controls section with modern buttons
        controls_frame = ctk.CTkFrame(wallpaper_frame)
        controls_frame.pack(fill="x", padx=10, pady=10)
        
        # Left side controls
        left_controls = ctk.CTkFrame(controls_frame)
        left_controls.pack(side="left", fill="x", expand=True)
        
        # Select wallpaper button with icon
        select_btn = ctk.CTkButton(
            left_controls,
            text="Select Wallpaper",
            command=self.select_wallpaper,
            fg_color="#007AFF",
            hover_color="#0056b3"
        )
        select_btn.pack(side="left", padx=5)
        
        # Unsplash button
        unsplash_btn = ctk.CTkButton(
            left_controls,
            text="Get from Unsplash",
            command=self.get_unsplash_wallpaper,
            fg_color="#FF6B6B",
            hover_color="#FF5252"
        )
        unsplash_btn.pack(side="left", padx=5)
        
        # Right side controls
        right_controls = ctk.CTkFrame(controls_frame)
        right_controls.pack(side="right", fill="x", expand=True)
        
        # Wallpaper style with modern radio buttons
        style_frame = ctk.CTkFrame(right_controls)
        style_frame.pack(side="left", padx=5)
        
        ctk.CTkLabel(style_frame, text="Style:").pack(side="left")
        self.style_var = ctk.StringVar(value=self.settings["wallpaper_style"])
        style_options = ["fill", "fit", "center", "tile"]
        
        for style in style_options:
            radio = ctk.CTkRadioButton(
                style_frame,
                text=style.capitalize(),
                variable=self.style_var,
                value=style,
                command=self.update_wallpaper_style,
                fg_color="#007AFF",
                hover_color="#0056b3"
            )
            radio.pack(side="left", padx=5)
        
        # Apply button with animation
        apply_btn = ctk.CTkButton(
            right_controls,
            text="Apply Wallpaper",
            command=self.apply_wallpaper,
            fg_color="#28a745",
            hover_color="#218838"
        )
        apply_btn.pack(side="right", padx=5)
        
        # Categories section
        categories_frame = ctk.CTkFrame(wallpaper_frame)
        categories_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            categories_frame,
            text="Categories",
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)
        
        # Category checkboxes
        categories = ["Nature", "Abstract", "Minimal", "Dark", "Light", "Space", "Architecture", "Art"]
        self.category_vars = {}
        
        for category in categories:
            var = ctk.BooleanVar(value=category in self.settings["wallpaper_categories"])
            self.category_vars[category] = var
            checkbox = ctk.CTkCheckBox(
                categories_frame,
                text=category,
                variable=var,
                command=self.update_categories
            )
            checkbox.pack(side="left", padx=5)
    
    def create_effects_tab(self, parent):
        # Effects section
        effects_frame = ctk.CTkFrame(parent)
        effects_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        ctk.CTkLabel(
            effects_frame,
            text="Image Effects",
            font=("Helvetica", 24, "bold")
        ).pack(pady=10)
        
        # Effect sliders
        effects = [
            ("Brightness", "brightness", 0.0, 2.0),
            ("Contrast", "contrast", 0.0, 2.0),
            ("Saturation", "saturation", 0.0, 2.0),
            ("Blur", "blur", 0, 10)
        ]
        
        self.effect_vars = {}
        
        for label, key, min_val, max_val in effects:
            frame = ctk.CTkFrame(effects_frame)
            frame.pack(fill="x", padx=10, pady=5)
            
            ctk.CTkLabel(frame, text=label).pack(side="left")
            
            var = ctk.DoubleVar(value=self.settings["image_effects"][key])
            self.effect_vars[key] = var
            
            slider = ctk.CTkSlider(
                frame,
                from_=min_val,
                to=max_val,
                variable=var,
                command=lambda v, k=key: self.update_effect(k, float(v))
            )
            slider.pack(side="left", fill="x", expand=True, padx=10)
            
            value_label = ctk.CTkLabel(frame, text=f"{var.get():.1f}")
            value_label.pack(side="right")
    
    def create_overlays_tab(self, parent):
        # Overlays section
        overlays_frame = ctk.CTkFrame(parent)
        overlays_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        ctk.CTkLabel(
            overlays_frame,
            text="Wallpaper Overlays",
            font=("Helvetica", 24, "bold")
        ).pack(pady=10)
        
        # Custom overlay section
        custom_frame = ctk.CTkFrame(overlays_frame)
        custom_frame.pack(fill="x", padx=10, pady=10)
        
        # Enable custom overlay
        self.custom_overlay_var = ctk.BooleanVar(value=self.settings["custom_overlay"]["enabled"])
        ctk.CTkCheckBox(
            custom_frame,
            text="Enable Custom Overlay",
            variable=self.custom_overlay_var,
            command=self.toggle_custom_overlay
        ).pack(pady=5)
        
        # Color picker
        color_frame = ctk.CTkFrame(custom_frame)
        color_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(color_frame, text="Overlay Color:").pack(side="left")
        self.overlay_color_var = ctk.StringVar(value=self.settings["custom_overlay"]["color"])
        color_entry = ctk.CTkEntry(
            color_frame,
            textvariable=self.overlay_color_var,
            width=100
        )
        color_entry.pack(side="left", padx=5)
        
        color_picker_btn = ctk.CTkButton(
            color_frame,
            text="Pick Color",
            command=self.pick_overlay_color
        )
        color_picker_btn.pack(side="left", padx=5)
        
        # Opacity slider
        opacity_frame = ctk.CTkFrame(custom_frame)
        opacity_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(opacity_frame, text="Opacity:").pack(side="left")
        self.overlay_opacity_var = ctk.DoubleVar(value=self.settings["custom_overlay"]["opacity"])
        opacity_slider = ctk.CTkSlider(
            opacity_frame,
            from_=0,
            to=1,
            variable=self.overlay_opacity_var,
            command=lambda v: self.update_overlay_opacity(float(v))
        )
        opacity_slider.pack(side="left", fill="x", expand=True, padx=10)
        
        # Clock overlay section
        clock_frame = ctk.CTkFrame(overlays_frame)
        clock_frame.pack(fill="x", padx=10, pady=10)
        
        # Enable clock overlay
        self.clock_overlay_var = ctk.BooleanVar(value=self.settings["clock_overlay"]["enabled"])
        ctk.CTkCheckBox(
            clock_frame,
            text="Enable Clock Overlay",
            variable=self.clock_overlay_var,
            command=self.toggle_clock_overlay
        ).pack(pady=5)
        
        # Clock position
        position_frame = ctk.CTkFrame(clock_frame)
        position_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(position_frame, text="Position:").pack(side="left")
        self.clock_position_var = ctk.StringVar(value=self.settings["clock_overlay"]["position"])
        positions = ["top-left", "top-right", "bottom-left", "bottom-right"]
        
        for pos in positions:
            radio = ctk.CTkRadioButton(
                position_frame,
                text=pos.replace("-", " ").title(),
                variable=self.clock_position_var,
                value=pos,
                command=self.update_clock_position
            )
            radio.pack(side="left", padx=5)
        
        # Clock color
        clock_color_frame = ctk.CTkFrame(clock_frame)
        clock_color_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(clock_color_frame, text="Clock Color:").pack(side="left")
        self.clock_color_var = ctk.StringVar(value=self.settings["clock_overlay"]["color"])
        clock_color_entry = ctk.CTkEntry(
            clock_color_frame,
            textvariable=self.clock_color_var,
            width=100
        )
        clock_color_entry.pack(side="left", padx=5)
        
        clock_color_picker_btn = ctk.CTkButton(
            clock_color_frame,
            text="Pick Color",
            command=self.pick_clock_color
        )
        clock_color_picker_btn.pack(side="left", padx=5)
        
        # Clock font size
        font_size_frame = ctk.CTkFrame(clock_frame)
        font_size_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(font_size_frame, text="Font Size:").pack(side="left")
        self.clock_font_size_var = ctk.StringVar(value=str(self.settings["clock_overlay"]["font_size"]))
        font_size_entry = ctk.CTkEntry(
            font_size_frame,
            textvariable=self.clock_font_size_var,
            width=50
        )
        font_size_entry.pack(side="left", padx=5)
    
    def create_theme_tab(self, parent):
        # Theme section
        theme_frame = ctk.CTkFrame(parent)
        theme_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        ctk.CTkLabel(
            theme_frame,
            text="Theme Customization",
            font=("Helvetica", 24, "bold")
        ).pack(pady=10)
        
        # Theme color
        color_frame = ctk.CTkFrame(theme_frame)
        color_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(color_frame, text="Theme Color:").pack(side="left")
        self.theme_color_var = ctk.StringVar(value=self.settings["theme_color"])
        theme_color_entry = ctk.CTkEntry(
            color_frame,
            textvariable=self.theme_color_var,
            width=100
        )
        theme_color_entry.pack(side="left", padx=5)
        
        theme_color_picker_btn = ctk.CTkButton(
            color_frame,
            text="Pick Color",
            command=self.pick_theme_color
        )
        theme_color_picker_btn.pack(side="left", padx=5)
        
        # Accent color
        accent_frame = ctk.CTkFrame(theme_frame)
        accent_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(accent_frame, text="Accent Color:").pack(side="left")
        self.accent_color_var = ctk.StringVar(value=self.settings["accent_color"])
        accent_color_entry = ctk.CTkEntry(
            accent_frame,
            textvariable=self.accent_color_var,
            width=100
        )
        accent_color_entry.pack(side="left", padx=5)
        
        accent_color_picker_btn = ctk.CTkButton(
            accent_frame,
            text="Pick Color",
            command=self.pick_accent_color
        )
        accent_color_picker_btn.pack(side="left", padx=5)
        
        # Font size
        font_frame = ctk.CTkFrame(theme_frame)
        font_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(font_frame, text="Font Size:").pack(side="left")
        self.font_size_var = ctk.StringVar(value=str(self.settings["font_size"]))
        font_size_entry = ctk.CTkEntry(
            font_frame,
            textvariable=self.font_size_var,
            width=50
        )
        font_size_entry.pack(side="left", padx=5)
        
        # Dark mode toggle
        self.dark_mode_var = ctk.BooleanVar(value=self.settings["dark_mode"])
        dark_mode_switch = ctk.CTkSwitch(
            theme_frame,
            text="Dark Mode",
            variable=self.dark_mode_var,
            command=self.toggle_dark_mode
        )
        dark_mode_switch.pack(pady=10)
        
        # Apply theme button
        apply_theme_btn = ctk.CTkButton(
            theme_frame,
            text="Apply Theme",
            command=self.apply_theme,
            fg_color="#28a745",
            hover_color="#218838"
        )
        apply_theme_btn.pack(pady=10)
    
    def create_auto_change_tab(self, parent):
        # Auto-change section
        auto_change_frame = ctk.CTkFrame(parent)
        auto_change_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        ctk.CTkLabel(
            auto_change_frame,
            text="Automatic Wallpaper Change",
            font=("Helvetica", 24, "bold")
        ).pack(pady=10)
        
        # Enable auto-change
        self.auto_change_var = ctk.BooleanVar(value=self.settings["auto_change_wallpaper"])
        ctk.CTkCheckBox(
            auto_change_frame,
            text="Enable Automatic Wallpaper Change",
            variable=self.auto_change_var,
            command=self.toggle_auto_change
        ).pack(pady=5)
        
        # Change interval
        interval_frame = ctk.CTkFrame(auto_change_frame)
        interval_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(interval_frame, text="Change Interval:").pack(side="left")
        self.change_interval_var = ctk.StringVar(value=str(self.settings["change_interval"]))
        interval_entry = ctk.CTkEntry(
            interval_frame,
            textvariable=self.change_interval_var,
            width=50
        )
        interval_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(interval_frame, text="seconds").pack(side="left")
        
        # Start/Stop button
        self.auto_change_btn = ctk.CTkButton(
            auto_change_frame,
            text="Start Auto-Change" if not self.settings["auto_change_wallpaper"] else "Stop Auto-Change",
            command=self.toggle_auto_change,
            fg_color="#28a745" if not self.settings["auto_change_wallpaper"] else "#dc3545",
            hover_color="#218838" if not self.settings["auto_change_wallpaper"] else "#c82333"
        )
        self.auto_change_btn.pack(pady=10)
    
    def select_wallpaper(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.settings["wallpaper_path"] = file_path
            self.save_settings()
            self.update_preview(file_path)
    
    def get_unsplash_wallpaper(self):
        try:
            # Get random wallpaper from Unsplash
            headers = {"Authorization": f"Client-ID {self.unsplash_api_key}"}
            response = requests.get(
                f"{self.unsplash_base_url}/photos/random",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                image_url = data["urls"]["full"]
                
                # Download image
                response = requests.get(image_url)
                if response.status_code == 200:
                    # Save image temporarily
                    temp_path = "temp_wallpaper.jpg"
                    with open(temp_path, "wb") as f:
                        f.write(response.content)
                    
                    self.settings["wallpaper_path"] = temp_path
                    self.save_settings()
                    self.update_preview(temp_path)
                    
                    # Open Unsplash page in browser
                    webbrowser.open(data["links"]["html"])
            else:
                messagebox.showerror("Error", "Failed to fetch wallpaper from Unsplash")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get Unsplash wallpaper: {str(e)}")
    
    def update_preview(self, image_path):
        try:
            # Load and resize image for preview
            image = Image.open(image_path)
            
            # Apply effects
            if self.settings["image_effects"]["brightness"] != 1.0:
                image = ImageEnhance.Brightness(image).enhance(self.settings["image_effects"]["brightness"])
            if self.settings["image_effects"]["contrast"] != 1.0:
                image = ImageEnhance.Contrast(image).enhance(self.settings["image_effects"]["contrast"])
            if self.settings["image_effects"]["saturation"] != 1.0:
                image = ImageEnhance.Color(image).enhance(self.settings["image_effects"]["saturation"])
            if self.settings["image_effects"]["blur"] > 0:
                image = image.filter(Image.BLUR)
            
            # Calculate aspect ratio
            aspect_ratio = image.width / image.height
            # Set preview size
            preview_width = 300
            preview_height = int(preview_width / aspect_ratio)
            # Resize image
            image = image.resize((preview_width, preview_height), Image.Resampling.LANCZOS)
            
            # Add overlay if enabled
            if self.settings["custom_overlay"]["enabled"]:
                overlay = Image.new("RGBA", image.size, self.settings["custom_overlay"]["color"])
                image = Image.alpha_composite(image.convert("RGBA"), overlay)
            
            # Add clock overlay if enabled
            if self.settings["clock_overlay"]["enabled"]:
                # Create clock text
                now = datetime.now()
                clock_text = now.strftime("%H:%M:%S")
                
                # Create text image
                text_image = Image.new("RGBA", image.size, (0, 0, 0, 0))
                # Add clock text to image
                # (This part would need to be implemented with PIL's ImageDraw)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # Update preview label
            self.preview_label.configure(image=photo)
            self.preview_label.image = photo  # Keep a reference
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load preview: {str(e)}")
    
    def update_wallpaper_style(self):
        self.settings["wallpaper_style"] = self.style_var.get()
        self.save_settings()
    
    def update_categories(self):
        self.settings["wallpaper_categories"] = [
            category for category, var in self.category_vars.items() if var.get()
        ]
        self.save_settings()
    
    def update_effect(self, effect_type, value):
        self.settings["image_effects"][effect_type] = value
        self.save_settings()
        if self.settings["wallpaper_path"]:
            self.update_preview(self.settings["wallpaper_path"])
    
    def toggle_custom_overlay(self):
        self.settings["custom_overlay"]["enabled"] = self.custom_overlay_var.get()
        self.save_settings()
        if self.settings["wallpaper_path"]:
            self.update_preview(self.settings["wallpaper_path"])
    
    def pick_overlay_color(self):
        color = colorchooser.askcolor(title="Choose Overlay Color")[1]
        if color:
            self.overlay_color_var.set(color)
            self.settings["custom_overlay"]["color"] = color
            self.save_settings()
            if self.settings["wallpaper_path"]:
                self.update_preview(self.settings["wallpaper_path"])
    
    def update_overlay_opacity(self, value):
        self.settings["custom_overlay"]["opacity"] = value
        self.save_settings()
        if self.settings["wallpaper_path"]:
            self.update_preview(self.settings["wallpaper_path"])
    
    def toggle_clock_overlay(self):
        self.settings["clock_overlay"]["enabled"] = self.clock_overlay_var.get()
        self.save_settings()
        if self.settings["wallpaper_path"]:
            self.update_preview(self.settings["wallpaper_path"])
    
    def update_clock_position(self):
        self.settings["clock_overlay"]["position"] = self.clock_position_var.get()
        self.save_settings()
        if self.settings["wallpaper_path"]:
            self.update_preview(self.settings["wallpaper_path"])
    
    def pick_clock_color(self):
        color = colorchooser.askcolor(title="Choose Clock Color")[1]
        if color:
            self.clock_color_var.set(color)
            self.settings["clock_overlay"]["color"] = color
            self.save_settings()
            if self.settings["wallpaper_path"]:
                self.update_preview(self.settings["wallpaper_path"])
    
    def pick_theme_color(self):
        color = colorchooser.askcolor(title="Choose Theme Color")[1]
        if color:
            self.theme_color_var.set(color)
            self.settings["theme_color"] = color
            self.save_settings()
    
    def pick_accent_color(self):
        color = colorchooser.askcolor(title="Choose Accent Color")[1]
        if color:
            self.accent_color_var.set(color)
            self.settings["accent_color"] = color
            self.save_settings()
    
    def toggle_dark_mode(self):
        self.settings["dark_mode"] = self.dark_mode_var.get()
        self.save_settings()
    
    def toggle_auto_change(self):
        self.settings["auto_change_wallpaper"] = self.auto_change_var.get()
        self.save_settings()
        
        if self.settings["auto_change_wallpaper"]:
            self.auto_change_btn.configure(
                text="Stop Auto-Change",
                fg_color="#dc3545",
                hover_color="#c82333"
            )
            self.start_auto_change()
        else:
            self.auto_change_btn.configure(
                text="Start Auto-Change",
                fg_color="#28a745",
                hover_color="#218838"
            )
            self.stop_auto_change()
    
    def start_auto_change(self):
        def change_wallpaper():
            while self.settings["auto_change_wallpaper"]:
                self.get_unsplash_wallpaper()
                time.sleep(self.settings["change_interval"])
        
        thread = threading.Thread(target=change_wallpaper, daemon=True)
        thread.start()
    
    def stop_auto_change(self):
        self.settings["auto_change_wallpaper"] = False
        self.save_settings()
    
    def apply_wallpaper(self):
        if not self.settings["wallpaper_path"]:
            messagebox.showerror("Error", "Please select a wallpaper first!")
            return
        
        try:
            # Set wallpaper using Windows API
            ctypes.windll.user32.SystemParametersInfoW(
                self.SPI_SETDESKWALLPAPER,
                0,
                self.settings["wallpaper_path"],
                self.SPIF_UPDATEINIFILE | self.SPIF_SENDCHANGE
            )
            
            # Set wallpaper style
            style_map = {
                "fill": 10,  # WALLPAPER_STYLE_FILL
                "fit": 6,    # WALLPAPER_STYLE_FIT
                "center": 0, # WALLPAPER_STYLE_CENTER
                "tile": 2    # WALLPAPER_STYLE_TILE
            }
            
            # Update registry for wallpaper style
            key = win32api.RegOpenKey(
                win32con.HKEY_CURRENT_USER,
                "Control Panel\\Desktop",
                0,
                win32con.KEY_SET_VALUE
            )
            win32api.RegSetValueEx(key, "WallpaperStyle", 0, win32con.REG_SZ, str(style_map[self.settings["wallpaper_style"]]))
            win32api.RegCloseKey(key)
            
            messagebox.showinfo("Success", "Wallpaper applied successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply wallpaper: {str(e)}")
    
    def apply_theme(self):
        try:
            # Update settings
            self.settings.update({
                "theme_color": self.theme_color_var.get(),
                "accent_color": self.accent_color_var.get(),
                "font_size": int(self.font_size_var.get()),
                "dark_mode": self.dark_mode_var.get()
            })
            self.save_settings()
            
            # Apply theme to the application
            ctk.set_appearance_mode("dark" if self.settings["dark_mode"] else "light")
            ctk.set_default_color_theme(self.settings["accent_color"])
            
            messagebox.showinfo("Success", "Theme applied successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply theme: {str(e)}")
    
    def get_current_wallpaper(self):
        try:
            # Get wallpaper path from registry
            key = win32api.RegOpenKey(
                win32con.HKEY_CURRENT_USER,
                "Control Panel\\Desktop",
                0,
                win32con.KEY_READ
            )
            wallpaper_path = win32api.RegQueryValueEx(key, "WallPaper")[0]
            win32api.RegCloseKey(key)
            return wallpaper_path
        except Exception:
            return "" 