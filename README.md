# JobWatchr 🚀

JobWatchr is a professional-grade, open-source service monitoring tool built with Python Flask. It allows you to monitor any database table for "pending" or "stuck" jobs and triggers email notifications via SendGrid when jobs exceed a defined time threshold.

## Features 

- **Multi-Database Support**: Monitor MySQL and PostgreSQL databases effortlessly.
- **Dynamic Configuration**: Auto-fetches tables and columns from your database for seamless setup.
- **Visual Dashboard**: Real-time statistics on active and inactive monitors.
- **Customizable Thresholds**: Define how many hours a job can stay "pending" before an alert is triggered.
- **SendGrid Integration**: Professional email alerts with detailed job info (ID, Timestamp).
- **Multiple Recipients**: Send alerts to multiple stakeholders simultaneously.
- **Global Settings**: Securely manage your SendGrid API keys directly from the UI.



## Installation 

### 1. Clone the Repository
```bash
git clone https://github.com/thetimeloops/JobWatchr.git
cd JobWatchr
```

### 2. Create a Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```env
# Optional: Database URI for the JobWatchr app itself (Defaults to SQLite)
# SQLALCHEMY_DATABASE_URI=sqlite:///jobwatchr.db
```

### 5. Run the Application
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your browser.

## Configuration Guide 

1. **Setup SendGrid**: Go to the **Settings** tab and enter your SendGrid API Key and a Verified Sender Email.
2. **Add a Monitor**:
   - Click **Add New Monitor**.
   - Provide database connection details and click **Test Connection**.
   - Select the **Table**, **Primary ID Column**, **Status Column**, and **Timestamp Column**.
   - Define the **Status Value** (e.g., `pending` or `csvrequested`) and the **Threshold (Hours)**.
   - Add recipient emails and save.

## Tech Stack 

- **Backend**: Flask, Flask-SQLAlchemy, Flask-APScheduler
- **Database Support**: SQLAlchemy (MySQL, PostgreSQL)
- **UI**: Bootstrap 5, Bootstrap Icons
- **Email**: SendGrid API

## Contributing 

Contributions are welcome! Please feel free to submit a Pull Request.

## License 

This project is licensed under the MIT License.
