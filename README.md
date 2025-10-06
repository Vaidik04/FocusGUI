# Focus - Your Personal Growth Companion

Focus is a comprehensive productivity and self-improvement application designed to help you stay focused, track your habits, and achieve your goals. Built with Python and featuring a modern, user-friendly interface, Focus combines task management, habit tracking, and the Pomodoro technique to boost your productivity.

## Features

### Task Management
- Create, edit, and organize tasks with titles, descriptions, and due dates
- Set task priorities (Low, Medium, High)
- Track task status (Pending, In Progress, Completed)
- View task history and completion rates

### Habit Tracking
- Create daily, weekly, or monthly habits
- Track habit streaks and completion history
- Visualize your progress with streak counters
- Get reminders for habit completion

### Focus Timer (Pomodoro)
- Customizable focus sessions (15, 25, 30, 45, or 60 minutes)
- Break timer with configurable durations
- Long break after multiple sessions
- Task association with focus sessions
- Session notes and statistics

### Analytics
- Track your productivity over time
- View focus session statistics
- Monitor habit completion rates
- Visualize your progress with charts
- Filter data by time period (7 days, 30 days, 90 days, all time)

### Settings
- Customize app appearance (light/dark theme)
- Configure notification preferences
- Set default focus and break times
- Choose date and time formats
- Enable/disable sound effects
- Configure auto-save and backup options
- Export your data in various formats

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/focus.git
cd focus
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

## Requirements

- Python 3.8 or higher
- CustomTkinter
- Pillow
- SQLite3
- Pandas
- Matplotlib
- Plyer
- Python-dateutil

## Usage

1. **Getting Started**
   - Launch the application
   - Start by creating some tasks or habits
   - Use the Focus Timer to begin your first session

2. **Task Management**
   - Click on "Tasks" in the sidebar
   - Use the form on the right to create new tasks
   - View and manage your tasks in the list on the left

3. **Habit Tracking**
   - Navigate to "Habits" in the sidebar
   - Create new habits with desired frequency
   - Mark habits as complete to build your streak

4. **Focus Timer**
   - Go to "Focus Timer" in the sidebar
   - Select a task (optional) and set your focus duration
   - Start the timer and stay focused
   - Take breaks as scheduled

5. **Analytics**
   - Visit the "Analytics" section to view your progress
   - Use the time period selector to filter data
   - Explore different charts and statistics

6. **Settings**
   - Access "Settings" to customize your experience
   - Configure various options to suit your needs
   - Save your preferences

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- Inspired by the Pomodoro Technique
- Icons and resources from various open-source projects

## Support

If you encounter any issues or have suggestions, please open an issue in the GitHub repository. 