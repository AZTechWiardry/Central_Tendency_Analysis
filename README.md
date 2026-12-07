# Central Tendency Analysis Tool

A web-based statistical calculator developed using **Python, Flask, HTML, and CSS**. This project helps users calculate various statistical measures with formulas and step-by-step solutions.

## Features

- Supports three types of statistical data:
  - Individual Series
  - Ungrouped Frequency Distribution
  - Grouped Frequency Distribution
- Calculates the following statistical measures:
  - Mean
  - Median
  - Mode
  - Quartiles
  - Deciles
  - Percentiles
  - Mean Deviation
  - Coefficient of Mean Deviation
- Displays formulas for statistical calculations.
- Provides step-by-step solutions.
- Simple and user-friendly interface.
- Responsive design for desktop, tablet, and mobile devices.

## Technologies Used

- **Python** – Statistical calculations and backend logic.
- **Flask** – Python web framework.
- **HTML** – Website structure.
- **CSS** – Website design and styling.
- **Gunicorn** – Production web server.

## Project Structure

```text
Central_Tendency_Analysis/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── analysis.html
│   ├── calculator.html
│   ├── ungrouped.html
│   ├── grouped.html
│   └── about.html
│
└── static/
    └── css/
        └── style.css
```

## Installation and Setup

Follow these steps to run the project on your computer.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Central-Tendency-Analysis.git
```

### 2. Open the Project Folder

```bash
cd Central-Tendency-Analysis
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install Required Packages

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open the Website

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## How to Use

1. Open the website.
2. Select the required data type.
3. Enter the statistical data.
4. Select the calculations you want to perform.
5. Click the Calculate button.
6. View the results, formulas, and step-by-step solutions.

## Deployment

This project can be hosted online using **Render**.

Deployment configuration:

| Setting | Value |
|---|---|
| Environment | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |

Website hosting: [Render](https://render.com/)

## Project Information

**Project Title:** Central Tendency Analysis Tool Using Python: A Web-Based Statistical Calculator

**Course:** MCA – First Year

**Project Type:** Mini Project

## Project Contributors

- Aditya Zingade
- Gaurav Ghanate

## Future Enhancements

- Export statistical calculation results as PDF.
- Add more statistical calculations.
- Improve data visualization using charts and graphs.
- Enhance user experience and accessibility.

---

**Developed as an MCA First Year Mini Project.**
