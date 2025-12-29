# Bybit Market Scanner

This Streamlit application scans all USDT perpetual futures markets on the Bybit exchange. It applies a series of technical indicators to each market and generates a bullish or bearish "sentiment score" to identify potential trading signals across the entire exchange.

## Setup

Follow the steps below to run the project. These commands should be executed in a terminal or command prompt.

### 1. Create a Python Virtual Environment

It is best practice to create a virtual environment to isolate project dependencies from other Python projects on your system.

```bash
# Navigate to the project folder
cd bybit_scanner

# Create a virtual environment named 'venv'
python3 -m venv venv
```

### 2. Activate the Virtual Environment

You need to activate the created virtual environment.

**For Linux/macOS:**
```bash
source venv/bin/activate
```

**For Windows:**
```bash
.\venv\Scripts\activate
```

### 3. Install Required Libraries

Install all the libraries required by the project using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

## Running the Application

Once all required libraries are installed, you can start the Streamlit application with the following command:

```bash
streamlit run main.py
```

After running this command, a new tab will automatically open in your web browser loading the application interface. You can also access the application by navigating to `http://localhost:8501` in your browser.

```