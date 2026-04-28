# Principles of Programming - Project Report Template

> Team: `<name surname>`, `<name surname>`  
> Project title: `FitTrack Lite`  
> Course: Principles of Programming  
> Submission date: `<dd month yyyy>`

---

## 1) Introduction and Background

### Problem statement
Briefly explain the real-world problem your project addresses.

### Motivation
Why this topic matters for you and users.

### Context and relevance
How this project fits daily health/fitness tracking and why software is useful here.

---

## 2) Approach and Methodology

### Design overview
Describe the high-level architecture:
- UI layer (`ui.py`)
- business logic layer (`tracker.py`)
- data model layer (`models.py`)
- persistence layer (`storage.py`)

### Key assumptions
List your assumptions (for example, user enters valid daily data, local single-user storage is enough, etc.).

### Methodological choices
Explain why you selected:
- Tkinter GUI
- JSON local storage
- daily and weekly metric summaries

---

## 3) Programming Tools and Methods

### Language and libraries
- Python 3.x
- Tkinter (standard library GUI)
- Dataclasses and type hints
- JSON file storage

### Core programming concepts used
- Functions and modular design
- Classes and objects
- Conditionals and loops
- Lists/dictionaries for aggregation
- Input validation and error handling

### Important algorithms/logic
- Daily totals calculation (calories/water/workout)
- Weekly aggregation and goal compliance checks
- BMI computation and category mapping
- Goal-based recommendation generation

---

## 4) Results

### Functional results
Summarize what the app can do:
- add meal/water/workout logs
- show daily dashboard
- show weekly summary and chart
- display BMI + recommendations
- edit user profile and targets

### Demonstration examples
Include 2-4 screenshots:
1. dashboard
2. add-meal form
3. weekly report
4. profile page

### Discussion
What worked well and what you learned technically.

### Limitations and future work
Example ideas:
- multi-user support
- cloud sync
- richer analytics/charts
- mobile/web version

---

## References (optional, not included in 5 pages if course allows)

- Python documentation
- Tkinter documentation
- Any additional source used for formulas or guidance

