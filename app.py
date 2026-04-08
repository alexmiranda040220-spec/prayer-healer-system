from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, session
from flask_cors import CORS
import json
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
CORS(app)

# IMPORTANT - Secret key para sa session
app.secret_key = "your-secret-key-here-change-this-12345"
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

# File paths
VOLUNTEERS_FILE = 'healers.json'
LEADERS_FILE = 'leaders.json'

# ========== LOGIN REQUIRED DECORATOR ==========
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ========== VOLUNTEERS FUNCTIONS ==========
def load_volunteers():
    if os.path.exists(VOLUNTEERS_FILE):
        try:
            with open(VOLUNTEERS_FILE, 'r', encoding='utf-8') as file:
                return json.load(file)
        except:
            return []
    return []

def save_volunteers(volunteers):
    with open(VOLUNTEERS_FILE, 'w', encoding='utf-8') as file:
        json.dump(volunteers, file, indent=4, ensure_ascii=False)

# ========== LEADERS FUNCTIONS ==========
def load_leaders():
    if os.path.exists(LEADERS_FILE):
        try:
            with open(LEADERS_FILE, 'r', encoding='utf-8') as file:
                return json.load(file)
        except:
            return []
    return []

def save_leaders(leaders):
    with open(LEADERS_FILE, 'w', encoding='utf-8') as file:
        json.dump(leaders, file, indent=4, ensure_ascii=False)

# ========== STATIC FILES ==========
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# ========== LOGIN ROUTES ==========
@app.route('/login', methods=['GET', 'POST'])
def login():
    # Kung naka-login na, diretso sa index
    if session.get('logged_in'):
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple admin account
        if username == "admin" and password == "1234":
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Invalid username or password")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()  # Clear all session data
    return redirect(url_for('login'))

# ========== MAIN PAGE (PROTECTED) ==========
@app.route('/')
@login_required
def index():
    return render_template('index.html')

# ========== VOLUNTEERS API (PROTECTED) ==========
@app.route('/api/volunteers', methods=['GET'])
@login_required
def get_volunteers():
    return jsonify(load_volunteers())

@app.route('/api/volunteers', methods=['POST'])
@login_required
def add_volunteer():
    try:
        data = request.json
        volunteers = load_volunteers()

        # Generate new ID
        new_id = 1
        if volunteers:
            new_id = max(v['id'] for v in volunteers) + 1

        new_volunteer = {
            'id': new_id,
            'type': data.get('type', ''),
            'date_volunteered': data.get('date_volunteered', ''),
            'first_name': data.get('first_name', ''),
            'last_name': data.get('last_name', ''),
            'middle_name': data.get('middle_name', ''),
            'address': data.get('address', ''),
            'age': data.get('age'),
            'gender': data.get('gender', ''),
            'contact': data.get('contact', ''),
            'parish': data.get('parish', ''),
            'parish_priest': data.get('parish_priest', ''),
            'parish_address': data.get('parish_address', ''),
            'leader_id': data.get('leader_id'),
            'status': data.get('status', ''),
            'date_registered': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        volunteers.append(new_volunteer)
        save_volunteers(volunteers)

        return jsonify({'success': True, 'message': 'Volunteer added successfully!', 'id': new_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/volunteers/<int:volunteer_id>', methods=['PUT'])
@login_required
def update_volunteer(volunteer_id):
    try:
        data = request.json
        volunteers = load_volunteers()
        updated = False

        for volunteer in volunteers:
            if volunteer['id'] == volunteer_id:
                volunteer.update(data)
                volunteer['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                updated = True
                break

        if updated:
            save_volunteers(volunteers)
            return jsonify({'success': True, 'message': 'Volunteer updated successfully!'})
        return jsonify({'success': False, 'message': 'Volunteer not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/volunteers/<int:volunteer_id>', methods=['DELETE'])
@login_required
def delete_volunteer(volunteer_id):
    try:
        volunteers = load_volunteers()
        volunteers = [v for v in volunteers if v['id'] != volunteer_id]
        save_volunteers(volunteers)
        return jsonify({'success': True, 'message': 'Volunteer deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# ========== LEADERS API (PROTECTED) ==========
@app.route('/api/leaders', methods=['GET'])
@login_required
def get_leaders():
    return jsonify(load_leaders())

@app.route('/api/leaders', methods=['POST'])
@login_required
def add_leader():
    try:
        data = request.json
        leaders = load_leaders()

        new_id = 1
        if leaders:
            new_id = max(l['id'] for l in leaders) + 1

        new_leader = {
            'id': new_id,
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'middle_name': data.get('middle_name', ''),
            'address': data['address'],
            'age': data['age'],
            'gender': data['gender'],
            'contact': data['contact'],
            'parish': data['parish'],
            'parish_priest': data['parish_priest'],
            'parish_address': data['parish_address'],
            'status': data.get('status', 'Active'),
            'date_registered': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        leaders.append(new_leader)
        save_leaders(leaders)
        return jsonify({'success': True, 'message': 'Leader added successfully!', 'id': new_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/leaders/<int:leader_id>', methods=['PUT'])
@login_required
def update_leader(leader_id):
    try:
        data = request.json
        leaders = load_leaders()
        updated = False

        for leader in leaders:
            if leader['id'] == leader_id:
                leader.update(data)
                leader['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                updated = True
                break

        if updated:
            save_leaders(leaders)
            return jsonify({'success': True, 'message': 'Leader updated successfully!'})
        return jsonify({'success': False, 'message': 'Leader not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/leaders/<int:leader_id>', methods=['DELETE'])
@login_required
def delete_leader(leader_id):
    try:
        leaders = load_leaders()
        leaders = [l for l in leaders if l['id'] != leader_id]
        save_leaders(leaders)
        return jsonify({'success': True, 'message': 'Leader deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

if __name__ == '__main__':
    print("="*60)
    print("VOLUNTEER MANAGEMENT SYSTEM")
    print("="*60)
    print("Login page: http://127.0.0.1:5000/login")
    print("Username: admin")
    print("Password: 1234")
    print("="*60)
    app.run(host='0.0.0.0', port=5000, debug=True)