# Price Tracker Automation Pipeline

Modular Python pipeline built for the **Insight Forge Python Development Internship**. It scrapes book data from [Books to Scrape](https://books.toscrape.com), cleans and stores prices with history, and triggers alerts on price drops.

## Setup Instructions

1. **Create & activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your optional alert credentials:
   ```bash
   cp .env.example .env
   ```

## Usage

- **Run the scraper pipeline once (Task 1):**
  ```bash
  python main.py
  ```
- **Run unit tests:**
  ```bash
  pytest
  ```
- **Run local scheduler (Task 2 testing):**
  ```bash
  python scheduler.py
  ```
