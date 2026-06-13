# Expense Manager Handover Guide

This project has been set up for easy local use. No cloud hosting or server management is required.

## Prerequisites

- **Python**: Ensure Python is installed on the computer. 
  - Download link: [python.org](https://www.python.org/downloads/)
  - During installation, make sure to check the box **"Add Python to PATH"**.

## How to Start the Application

1. Open the project folder.
2. Double-click the file named **`Start_Expense_Manager.bat`**.
3. A terminal window will open. Do not close it while you are using the app.
4. Your default web browser will automatically open to `http://127.0.0.1:8000`.

## How to Stop

- To stop the application, simply close the black terminal window or press `Ctrl + C` in it.

## Troubleshooting

- **First Run**: The first time you run the `.bat` file, it may take a few minutes to set up the environment and install dependencies.
- **Database**: All data is stored in the `db.sqlite3` file within this folder. Keep a backup of this folder to ensure your data is safe.
- **Port Conflict**: If another app is using port 8000, the server might fail to start. Contact your developer if this happens.
