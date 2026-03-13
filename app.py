from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os

app = Flask(__name__, static_folder='static')
CORS(app)

# MongoDB connection
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI)
db = client['study_planner']
tasks_col = db['tasks']
sessions_col = db['sessions']
subjects_col = db['subjects']

def serialize(doc):
    if doc is None:
        return None
    doc['_id'] = str(doc['_id'])
    return doc

# ─── SUBJECTS ────────────────────────────────────────────────────────────────

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    subjects = list(subjects_col.find())
    return jsonify([serialize(s) for s in subjects])

@app.route('/api/subjects', methods=['POST'])
def create_subject():
    data = request.json
    subject = {
        'name': data['name'],
        'color': data.get('color', '#6366f1'),
        'icon': data.get('icon', '📚'),
        'created_at': datetime.utcnow().isoformat()
    }
    result = subjects_col.insert_one(subject)
    subject['_id'] = str(result.inserted_id)
    return jsonify(subject), 201

@app.route('/api/subjects/<id>', methods=['DELETE'])
def delete_subject(id):
    subjects_col.delete_one({'_id': ObjectId(id)})
    return jsonify({'deleted': id})

# ─── TASKS ───────────────────────────────────────────────────────────────────

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = list(tasks_col.find().sort('due_date', 1))
    return jsonify([serialize(t) for t in tasks])

@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.json
    task = {
        'title': data['title'],
        'subject_id': data.get('subject_id'),
        'subject_name': data.get('subject_name', 'General'),
        'subject_color': data.get('subject_color', '#6366f1'),
        'due_date': data.get('due_date'),
        'priority': data.get('priority', 'medium'),  # low / medium / high
        'estimated_hours': data.get('estimated_hours', 1),
        'completed': False,
        'notes': data.get('notes', ''),
        'created_at': datetime.utcnow().isoformat()
    }
    result = tasks_col.insert_one(task)
    task['_id'] = str(result.inserted_id)
    return jsonify(task), 201

@app.route('/api/tasks/<id>', methods=['PATCH'])
def update_task(id):
    data = request.json
    tasks_col.update_one({'_id': ObjectId(id)}, {'$set': data})
    task = tasks_col.find_one({'_id': ObjectId(id)})
    return jsonify(serialize(task))

@app.route('/api/tasks/<id>', methods=['DELETE'])
def delete_task(id):
    tasks_col.delete_one({'_id': ObjectId(id)})
    return jsonify({'deleted': id})

# ─── STUDY SESSIONS ──────────────────────────────────────────────────────────

@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    sessions = list(sessions_col.find().sort('date', -1).limit(50))
    return jsonify([serialize(s) for s in sessions])

@app.route('/api/sessions', methods=['POST'])
def log_session():
    data = request.json
    session = {
        'subject_id': data.get('subject_id'),
        'subject_name': data.get('subject_name', 'General'),
        'subject_color': data.get('subject_color', '#6366f1'),
        'duration_minutes': data.get('duration_minutes', 0),
        'notes': data.get('notes', ''),
        'date': data.get('date', datetime.utcnow().isoformat()),
        'created_at': datetime.utcnow().isoformat()
    }
    result = sessions_col.insert_one(session)
    session['_id'] = str(result.inserted_id)
    return jsonify(session), 201

# ─── STATS ───────────────────────────────────────────────────────────────────

@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_tasks = tasks_col.count_documents({})
    completed_tasks = tasks_col.count_documents({'completed': True})
    pending_tasks = total_tasks - completed_tasks

    all_sessions = list(sessions_col.find())
    total_minutes = sum(s.get('duration_minutes', 0) for s in all_sessions)

    # Hours per subject
    subject_hours = {}
    for s in all_sessions:
        name = s.get('subject_name', 'General')
        color = s.get('subject_color', '#6366f1')
        if name not in subject_hours:
            subject_hours[name] = {'minutes': 0, 'color': color}
        subject_hours[name]['minutes'] += s.get('duration_minutes', 0)

    return jsonify({
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks else 0, 1),
        'total_study_hours': round(total_minutes / 60, 1),
        'total_sessions': len(all_sessions),
        'subject_hours': subject_hours
    })

# ─── SERVE FRONTEND ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
