# Smart Packing Reminder

## Problem statement
Students forget something important on every trip and every hostel return.

## Solution
A Streamlit app that creates a checklist for the trip, warns about unpacked
important items before leaving, and remembers what was forgotten.

## Features
- Checklist based on trip type, number of days and weather
- Add your own items
- Packing progress bar
- "I am about to leave" warning
- Forgotten items are marked important in future checklists
- History table and chart

## How to run
1. Install Python 3.9 or later
2. Open a terminal in this folder
3. `pip install -r requirements.txt`
4. `streamlit run app.py`

## Files
- `app.py` - user interface
- `logic.py` - checklist rules and data saving
- `data.json` - created automatically while using the app

## Python concepts used
Functions, lists, tuples, dictionaries, file handling, JSON, exception handling,
modules and sorting with lambda.

## Limitations and future scope
Single user only. Later: login for each student and phone notifications.
