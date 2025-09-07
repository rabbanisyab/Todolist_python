from flask import Flask, render_template, request, redirect, url_for
import json, os
from datetime import datetime, timedelta

app = Flask(__name__)
DATA_FILE = 'data/tugas.json'

def load_tasks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            tasks = json.load(f)
            for t in tasks:
                if 'sub_tugas' not in t:
                    t['sub_tugas'] = []
            return tasks
    return []

def save_tasks(tasks):
    with open(DATA_FILE, 'w') as f:
        json.dump(tasks, f, indent=4)

@app.route('/')
def dashboard():
    tasks = load_tasks()
    now = datetime.now()
    notifications = []

    # Pagination setup
    page = request.args.get('page', 1, type=int)  
    per_page = 5 
    total = len(tasks)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_tasks = tasks[start:end]

    # Notifikasi deadline
    for task in tasks:
        for sub in task.get('sub_tugas', []):
            try:
                deadline = datetime.strptime(sub['deadline'], '%Y-%m-%dT%H:%M')
                if deadline - now <= timedelta(days=1) and not sub.get('selesai', False):
                    notifications.append({
                        "judul": sub['judul'],
                        "deadline": sub['deadline'],
                        "parent": task['judul']
                    })
            except:
                continue

    #kirim data
    return render_template(
        'dashboard.html',
        tasks=paginated_tasks,   
        notifications=notifications,
        page=page, 
        per_page=per_page, 
        total=total
    )

@app.route('/tambah_tugas', methods=['POST'])
def tambah_tugas():
    judul = request.form['judul']
    tasks = load_tasks()
    new_task = {
        "id": len(tasks),
        "judul": judul,
        "sub_tugas": []
    }
    tasks.append(new_task)
    save_tasks(tasks)
    return redirect(url_for('dashboard'))

@app.route('/detail/<int:task_id>')
def detail(task_id):
    tasks = load_tasks()
    task = next((t for t in tasks if t['id'] == task_id), None)
    if task:
        return render_template('detail.html', task=task, task_id=task_id)
    return "Tugas tidak ditemukan", 404

@app.route('/detail/<int:task_id>/tambah_subtugas', methods=['POST'])
def tambah_subtugas(task_id):
    judul = request.form['judul']
    deadline = request.form['deadline']
    tasks = load_tasks()

    for task in tasks:
        if task['id'] == task_id:
            task['sub_tugas'].append({
                "judul": judul,
                "deadline": deadline,
                "selesai": False
            })
            break

    save_tasks(tasks)
    return redirect(url_for('detail', task_id=task_id))

@app.route('/tugas/<int:task_id>/sub/<int:sub_id>/selesai', methods=['POST'])
def tandai_selesai(task_id, sub_id):
    tasks = load_tasks()

    try:
        # Ambil tugas utama
        task = tasks[task_id]

        # Tandai sub tugas sebagai selesai
        task['sub_tugas'][sub_id]['selesai'] = True

        # Simpan kembali
        save_tasks(tasks)
    except (IndexError, KeyError) as e:
        print("Terjadi error saat menandai sub-tugas selesai:", e)

    return redirect(url_for('detail', task_id=task_id))

if __name__ == '__main__':
    app.run(debug=True)

