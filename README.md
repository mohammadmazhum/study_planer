# StudyFlow — Study Planner

A full-stack study planner built with HTML, Python (Flask), and MongoDB.

## Features
- 📋 **Task Management** — Create, complete, and delete study tasks with priority levels
- 📚 **Subjects** — Organise tasks by subject with custom colors and emoji icons
- ⏱️ **Study Timer** — Built-in stopwatch to time your sessions
- 📈 **History** — View all logged study sessions with duration bars
- 📊 **Dashboard** — Overview stats: tasks, completion rate, hours studied, subject breakdown

## Project Structure
```
study-planner/
├── app.py              # Flask backend + REST API
├── requirements.txt    # Python dependencies
├── README.md
└── static/
    └── index.html      # Frontend (single-page app)
```

## Setup & Run

### 1. Install MongoDB
- macOS: `brew install mongodb-community && brew services start mongodb-community`
- Ubuntu: `sudo apt install mongodb && sudo systemctl start mongodb`
- Windows: Download from https://www.mongodb.com/try/download/community

### 2. Install Python dependencies
```bash
cd study-planner
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

Open your browser at **http://localhost:5000**

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/subjects | List all subjects |
| POST | /api/subjects | Create a subject |
| DELETE | /api/subjects/:id | Delete a subject |
| GET | /api/tasks | List all tasks (sorted by due date) |
| POST | /api/tasks | Create a task |
| PATCH | /api/tasks/:id | Update a task (e.g. mark complete) |
| DELETE | /api/tasks/:id | Delete a task |
| GET | /api/sessions | List study sessions |
| POST | /api/sessions | Log a study session |
| GET | /api/stats | Get dashboard statistics |

## Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `MONGO_URI` | `mongodb://localhost:27017/` | MongoDB connection string |

For MongoDB Atlas (cloud): set `MONGO_URI=mongodb+srv://user:pass@cluster.mongodb.net/`
