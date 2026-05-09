import pandas as pd
import numpy as np
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Gaurav%40700@localhost/taskdb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
socketio = SocketIO(app)

# ---------------- MODELS ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.String(500))
    priority = db.Column(db.String(50))
    status = db.Column(db.String(50))
    created_date = db.Column(db.DateTime)

# ---------------- HOME ROUTE ---------------- #

@app.route('/')
def home():
    return "Smart Task Management System Running"

# ---------------- REGISTER API ---------------- #

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        new_user = User(
            username=username,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return "User Registered Successfully"

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            return "Login Successful"

        else:
            return "Invalid Username or Password"

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():

    tasks = Task.query.all()

    return render_template(
        'dashboard.html',
        tasks=tasks
    )

@app.route('/add-task', methods=['POST'])
def add_task():

    title = request.form['title']
    description = request.form['description']
    priority = request.form['priority']
    status = request.form['status']

    new_task = Task(
        title=title,
        description=description,
        priority=priority,
        status=status,
        created_date=datetime.utcnow()
    )

    db.session.add(new_task)
    db.session.commit()
    socketio.emit(
    'new_task',
    {'message': 'New Task Added Successfully'}
)

    return redirect('/dashboard')

@app.route('/delete-task/<int:id>')
def delete_task(id):

    task = Task.query.get(id)

    db.session.delete(task)

    db.session.commit()

    return redirect('/dashboard')
@app.route('/update-task/<int:id>', methods=['GET', 'POST'])
def update_task(id):

    task = Task.query.get(id)

    if request.method == 'POST':

        task.title = request.form['title']
        task.description = request.form['description']
        task.priority = request.form['priority']
        task.status = request.form['status']

        db.session.commit()

        return redirect('/dashboard')

    return render_template(
        'update_task.html',
        task=task
    )

@app.route('/analytics')
def analytics():

    tasks = Task.query.all()

    data = []

    for task in tasks:

        data.append({
            "title": task.title,
            "status": task.status
        })

    df = pd.DataFrame(data)

    total_tasks = len(df)

    completed_tasks = len(
        df[df['status'] == 'Completed']
    )

    pending_tasks = total_tasks - completed_tasks

    if total_tasks > 0:
        completion_percentage = np.round(
            (completed_tasks / total_tasks) * 100,
            2
        )
    else:
        completion_percentage = 0

    return render_template(
        'analytics.html',
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        completion_percentage=completion_percentage
    )

# ---------------- CREATE TABLES ---------------- #

with app.app_context():
    db.create_all()

# ---------------- RUN APP ---------------- #

if __name__ == '__main__':
    socketio.run(app, debug=True)