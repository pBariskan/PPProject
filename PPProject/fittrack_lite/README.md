# FitTrack Lite

FitTrack Lite is a Python desktop app (Tkinter) for simple diet and fitness tracking.

## Features

- Dashboard with daily progress
- BMI + goal-based recommendation panel
- Visual goal progress bars (calories, water, workout)
- Add meal and calorie logs
- Add water intake logs
- Add workout logs
- Recipe finder from home ingredients
- Weekly summary table + 7-day workout chart
- Editable profile and daily targets
- Local JSON data persistence

## Project Structure

- `main.py` - app entry point
- `ui.py` - Tkinter user interface
- `tracker.py` - business logic and summaries
- `models.py` - data models
- `storage.py` - local JSON storage
- `recipes.py` - recipe catalog and ingredient normalization
- `data/fittrack_data.json` - saved user data (auto-created)
- `REPORT_TEMPLATE.md` - report template aligned with course rubric

## Requirements

- Python 3.10+
- No external dependencies (Tkinter is included with standard Python on most systems)

## Run

```bash
python3 main.py
```

## Notes

- Data is saved automatically after each action.
- Default profile values are created on first launch.
