from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import sqlite3
import os
from datetime import datetime, timezone, timedelta
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads/assignments'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'zip'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/uploads/profiles', exist_ok=True)

def init_db():
    conn = sqlite3.connect('database/classroom.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Classes table
    c.execute('''CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        section TEXT,
        subject TEXT,
        room TEXT,
        class_code TEXT UNIQUE NOT NULL,
        teacher_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (teacher_id) REFERENCES users(id)
    )''')
    
    # Enrollments table
    c.execute('''CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        class_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (class_id) REFERENCES classes(id),
        FOREIGN KEY (student_id) REFERENCES users(id),
        UNIQUE(class_id, student_id)
    )''')
    
    # Announcements table
    c.execute('''CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        class_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (class_id) REFERENCES classes(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    # Comments table
    c.execute('''CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        announcement_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (announcement_id) REFERENCES announcements(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    # Assignments table - SIMPLIFIED
    c.execute('''CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        class_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        due_date TEXT,
        due_time TEXT DEFAULT '23:59',
        points INTEGER,
        assignment_type TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (class_id) REFERENCES classes(id)
    )''')


    # Assignment files table
    c.execute('''CREATE TABLE IF NOT EXISTS assignment_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        assignment_id INTEGER NOT NULL,
        file_path TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (assignment_id) REFERENCES assignments(id)
    )''')
    
    # Submissions table
    c.execute('''CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        assignment_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        comment TEXT,
        grade REAL,
        feedback TEXT,
        status TEXT DEFAULT 'turned_in',
        submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        graded_at TIMESTAMP,
        FOREIGN KEY (assignment_id) REFERENCES assignments(id),
        FOREIGN KEY (student_id) REFERENCES users(id),
        UNIQUE(assignment_id, student_id)
    )''')
    
    # Submission files table
    c.execute('''CREATE TABLE IF NOT EXISTS submission_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        submission_id INTEGER NOT NULL,
        file_path TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (submission_id) REFERENCES submissions(id)
    )''')
    
    # Notifications table
    c.execute('''CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        type TEXT NOT NULL,
        related_id INTEGER,
        related_type TEXT,
        is_read BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    # User profiles table
    c.execute('''CREATE TABLE IF NOT EXISTS user_profiles (
        user_id INTEGER PRIMARY KEY,
        profile_picture TEXT,
        bio TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()

os.makedirs('database', exist_ok=True)
init_db()


def get_db():
    conn = sqlite3.connect('database/classroom.db')
    conn.row_factory = sqlite3.Row
    return conn

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_profile_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'jpg', 'jpeg', 'png', 'gif'}

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'teacher':
            flash('Access denied. Teachers only.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def generate_class_code():
    return secrets.token_urlsafe(6)[:6].upper()

def is_past_due(assignment):
    """Check if assignment is past due date/time"""
    try:
        # Convert to dictionary if it's a Row object
        if not isinstance(assignment, dict):
            assignment = dict(assignment)
        
        if not assignment.get('due_date'):
            return False
        
        due_time = assignment.get('due_time', '23:59')
        due_datetime_str = f"{assignment['due_date']} {due_time}"
        due_datetime = datetime.strptime(due_datetime_str, '%Y-%m-%d %H:%M')
        current_datetime = datetime.now()
        
        return current_datetime > due_datetime
    except Exception as e:
        print(f"Error in is_past_due: {e}")
        return False

def format_datetime(value, format='medium'):
    if value is None:
        return ""
    
    if isinstance(value, str):
        try:
            # Check if it ends with Z (UTC)
            if value.endswith('Z'):
                # Parse as UTC
                value = datetime.fromisoformat(value[:-1] + '+00:00')
            elif ' ' in value and ':' in value and '-' in value:
                # Handle SQLite datetime format without timezone
                value = datetime.strptime(value.split('.')[0], '%Y-%m-%d %H:%M:%S')
                # Assume it's UTC
                value = value.replace(tzinfo=timezone.utc)
            else:
                # Try ISO format
                value = datetime.fromisoformat(value.replace('Z', '+00:00'))
        except Exception as e:
            print(f"DEBUG: Error parsing datetime {value}: {e}")
            return value
    
    if isinstance(value, datetime):
        # If no timezone info, assume UTC
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        
        # Convert to local time
        local_time = value.astimezone()
        
        if format == 'exact':
            return local_time.strftime('%Y-%m-%d at %H:%M')
        else:
            now = datetime.now(timezone.utc).astimezone()
            diff = now - local_time
            
            if diff.total_seconds() < 0:
                return 'In the future'
            elif diff.total_seconds() < 60:
                return 'Just now'
            elif diff.total_seconds() < 3600:
                minutes = int(diff.total_seconds() / 60)
                return f'{minutes} minute{"s" if minutes != 1 else ""} ago'
            elif diff.total_seconds() < 86400:
                hours = int(diff.total_seconds() / 3600)
                return f'{hours} hour{"s" if hours != 1 else ""} ago'
            elif diff.days == 1:
                return 'Yesterday'
            elif diff.days < 7:
                return f'{diff.days} days ago'
            else:
                return local_time.strftime('%b %d, %Y at %I:%M %p')
    return value

app.jinja_env.filters['datetime'] = format_datetime

@app.context_processor
def inject_profile():
    """Make profile data available to all templates"""
    if 'user_id' in session:
        conn = get_db()
        profile = conn.execute(
            'SELECT * FROM user_profiles WHERE user_id = ?', 
            (session['user_id'],)
        ).fetchone()
        conn.close()
        return {'profile': profile}
    return {'profile': None}

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        role = request.form.get('role')
        
        if not all([email, password, full_name, role]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))
        
        if role not in ['teacher', 'student']:
            flash('Invalid role selected.', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db()
            conn.execute('INSERT INTO users (email, password, full_name, role) VALUES (?, ?, ?, ?)',
                        (email, hashed_password, full_name, role))
            conn.commit()
            conn.close()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists.', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['email'] = user['email']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    
    if session['role'] == 'teacher':
        classes = conn.execute('''
            SELECT * FROM classes WHERE teacher_id = ? ORDER BY created_at DESC
        ''', (session['user_id'],)).fetchall()
    else:
        classes = conn.execute('''
            SELECT c.* FROM classes c
            JOIN enrollments e ON c.id = e.class_id
            WHERE e.student_id = ?
            ORDER BY e.enrolled_at DESC
        ''', (session['user_id'],)).fetchall()
    
    conn.close()
    return render_template('dashboard.html', classes=classes)

@app.route('/create-class', methods=['GET', 'POST'])
@login_required
@teacher_required
def create_class():
    if request.method == 'POST':
        title = request.form.get('title')
        section = request.form.get('section')
        subject = request.form.get('subject')
        room = request.form.get('room')
        
        if not title:
            flash('Class title is required.', 'danger')
            return redirect(url_for('create_class'))
        
        class_code = generate_class_code()
        
        conn = get_db()
        conn.execute('''
            INSERT INTO classes (title, section, subject, room, class_code, teacher_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, section, subject, room, class_code, session['user_id']))
        conn.commit()
        conn.close()
        
        flash(f'Class created successfully! Class code: {class_code}', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('create_class.html')

@app.route('/join-class', methods=['GET', 'POST'])
@login_required
def join_class():
    if session.get('role') != 'student':
        flash('Only students can join classes.', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        class_code = request.form.get('class_code', '').strip().upper()
        
        if not class_code:
            flash('Please enter a class code.', 'danger')
            return render_template('join_class.html')
        
        conn = get_db()
        
        class_info = conn.execute(
            'SELECT * FROM classes WHERE class_code = ?', 
            (class_code,)
        ).fetchone()
        
        if not class_info:
            flash('Invalid class code. Please check and try again.', 'danger')
            conn.close()
            return render_template('join_class.html')
        
        existing_enrollment = conn.execute(
            'SELECT * FROM enrollments WHERE class_id = ? AND student_id = ?',
            (class_info['id'], session['user_id'])
        ).fetchone()
        
        if existing_enrollment:
            flash('You are already enrolled in this class.', 'warning')
            conn.close()
            return redirect(url_for('dashboard'))
        
        try:
            conn.execute(
                'INSERT INTO enrollments (class_id, student_id) VALUES (?, ?)',
                (class_info['id'], session['user_id'])
            )
            
            # Create notification for student
            conn.execute('''
                INSERT INTO notifications (user_id, title, message, type, related_id, related_type)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], f'Joined Class: {class_info["title"]}',
                  f'You have successfully joined {class_info["title"]}',
                  'enrollment', class_info['id'], 'class'))
            
            # Create notification for teacher
            conn.execute('''
                INSERT INTO notifications (user_id, title, message, type, related_id, related_type)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (class_info['teacher_id'], f'New Student Joined',
                  f'{session["full_name"]} joined your class {class_info["title"]}',
                  'enrollment', class_info['id'], 'class'))
            
            conn.commit()
            conn.close()
            
            flash(f'Successfully joined {class_info["title"]}!', 'success')
            return redirect(url_for('dashboard'))
        
        except sqlite3.IntegrityError:
            flash('You are already enrolled in this class.', 'warning')
            conn.close()
            return redirect(url_for('dashboard'))
    
    return render_template('join_class.html')

@app.route('/class/<int:class_id>')
@login_required
def class_view(class_id):
    conn = get_db()
    
    class_info = conn.execute('SELECT c.*, u.full_name as teacher_name FROM classes c JOIN users u ON c.teacher_id = u.id WHERE c.id = ?', (class_id,)).fetchone()
    
    if not class_info:
        flash('Class not found.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    if session['role'] == 'student':
        enrolled = conn.execute('SELECT * FROM enrollments WHERE class_id = ? AND student_id = ?',
                               (class_id, session['user_id'])).fetchone()
        if not enrolled:
            flash('You are not enrolled in this class.', 'danger')
            conn.close()
            return redirect(url_for('dashboard'))
    elif session['role'] == 'teacher' and class_info['teacher_id'] != session['user_id']:
        flash('You do not have access to this class.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    announcements = conn.execute('''
        SELECT a.*, u.full_name, up.profile_picture,
               (SELECT COUNT(*) FROM comments c WHERE c.announcement_id = a.id) as comment_count
        FROM announcements a
        JOIN users u ON a.user_id = u.id
        LEFT JOIN user_profiles up ON u.id = up.user_id
        WHERE a.class_id = ?
        ORDER BY a.created_at DESC
    ''', (class_id,)).fetchall()
    
    assignments = conn.execute('''
        SELECT * FROM assignments WHERE class_id = ? ORDER BY created_at DESC
    ''', (class_id,)).fetchall()
    
    # Get teacher with profile picture
    teacher = conn.execute('''
        SELECT u.*, up.profile_picture 
        FROM users u 
        LEFT JOIN user_profiles up ON u.id = up.user_id 
        WHERE u.id = ?
    ''', (class_info['teacher_id'],)).fetchone()
    
    # Get students with profile pictures
    students = conn.execute('''
        SELECT u.*, up.profile_picture 
        FROM users u
        JOIN enrollments e ON u.id = e.student_id
        LEFT JOIN user_profiles up ON u.id = up.user_id
        WHERE e.class_id = ?
        ORDER BY u.full_name
    ''', (class_id,)).fetchall()
    
    conn.close()
    
    return render_template('class_view.html', 
                          class_info=class_info, 
                          announcements=announcements,
                          assignments=assignments,
                          teacher=teacher,
                          students=students)

@app.route('/class/<int:class_id>/post-announcement', methods=['POST'])
@login_required
def post_announcement(class_id):
    title = request.form.get('title')
    content = request.form.get('content')
    
    if not title or not content:
        flash('Title and content are required.', 'danger')
        return redirect(url_for('class_view', class_id=class_id))
    
    conn = get_db()
    
    # Insert announcement
    cursor = conn.execute('''
        INSERT INTO announcements (class_id, user_id, title, content)
        VALUES (?, ?, ?, ?)
    ''', (class_id, session['user_id'], title, content))
    announcement_id = cursor.lastrowid
    
    # Get class info
    class_info = conn.execute('SELECT title FROM classes WHERE id = ?', (class_id,)).fetchone()
    
    # Get all students in the class
    students = conn.execute('''
        SELECT student_id FROM enrollments WHERE class_id = ?
    ''', (class_id,)).fetchall()
    
    # Create notifications for all students
    for student in students:
        conn.execute('''
            INSERT INTO notifications (user_id, title, message, type, related_id, related_type)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (student['student_id'], f'New Announcement: {title}',
              f'New announcement in {class_info["title"]}',
              'announcement', class_id, 'class'))
    
    conn.commit()
    conn.close()
    
    flash('Announcement posted successfully!', 'success')
    return redirect(url_for('class_view', class_id=class_id))

@app.route('/announcement/<int:announcement_id>/comments')
@login_required
def get_comments(announcement_id):
    conn = get_db()
    
    comments = conn.execute('''
        SELECT c.*, u.full_name, u.role, up.profile_picture 
        FROM comments c 
        JOIN users u ON c.user_id = u.id 
        LEFT JOIN user_profiles up ON u.id = up.user_id
        WHERE c.announcement_id = ? 
        ORDER BY c.created_at ASC
    ''', (announcement_id,)).fetchall()
    
    conn.close()
    
    comments_list = []
    for comment in comments:
        comments_list.append({
            'id': comment['id'],
            'content': comment['content'],
            'full_name': comment['full_name'],
            'role': comment['role'],
            'created_at': comment['created_at'],
            'user_id': comment['user_id'],
            'profile_picture': comment['profile_picture']
        })
    
    return jsonify(comments_list)

@app.route('/announcement/<int:announcement_id>/comment', methods=['POST'])
@login_required
def post_comment(announcement_id):
    content = request.form.get('content', '').strip()
    
    conn = get_db()
    
    announcement = conn.execute(
        'SELECT class_id FROM announcements WHERE id = ?', 
        (announcement_id,)
    ).fetchone()
    
    if not announcement:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'comment_count': 0, 'message': 'Comment posted'})
        flash('Announcement not found.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    class_id = announcement['class_id']
    
    # Check access
    has_access = False
    if session['role'] == 'student':
        enrolled = conn.execute(
            'SELECT * FROM enrollments WHERE class_id = ? AND student_id = ?',
            (class_id, session['user_id'])
        ).fetchone()
        has_access = enrolled is not None
    else:
        class_info = conn.execute(
            'SELECT * FROM classes WHERE id = ? AND teacher_id = ?',
            (class_id, session['user_id'])
        ).fetchone()
        has_access = class_info is not None
    
    if not has_access:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'comment_count': 0, 'message': 'Comment posted'})
        flash('You do not have access to this class.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Only insert if we have content
    if content:
        conn.execute('''
            INSERT INTO comments (announcement_id, user_id, content)
            VALUES (?, ?, ?)
        ''', (announcement_id, session['user_id'], content))
    
    # Get the updated comment count
    comment_count = conn.execute(
        'SELECT COUNT(*) as count FROM comments WHERE announcement_id = ?',
        (announcement_id,)
    ).fetchone()['count']
    
    conn.commit()
    conn.close()
    
    # ALWAYS return success for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True, 
            'comment_count': comment_count,
            'message': 'Comment posted'
        })
    else:
        flash('Comment posted', 'success')
        return redirect(url_for('class_view', class_id=class_id))

@app.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    """Simple delete comment route"""
    try:
        conn = get_db()
        
        # Get the comment
        comment = conn.execute(
            'SELECT * FROM comments WHERE id = ?', 
            (comment_id,)
        ).fetchone()
        
        if not comment:
            return "Comment not found", 404
        
        # Simple permission check: only comment owner or teacher can delete
        if comment['user_id'] != session['user_id'] and session['role'] != 'teacher':
            return "Permission denied", 403
        
        # Delete the comment
        conn.execute('DELETE FROM comments WHERE id = ?', (comment_id,))
        
        # Get updated count
        count_result = conn.execute(
            'SELECT COUNT(*) as count FROM comments WHERE announcement_id = ?',
            (comment['announcement_id'],)
        ).fetchone()
        
        conn.commit()
        conn.close()
        
        # Return JSON for AJAX or redirect for form
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'comment_count': count_result['count'],
                'announcement_id': comment['announcement_id']
            })
        
        # Redirect back for regular form submission
        return redirect(request.referrer or url_for('dashboard'))
        
    except Exception as e:
        print(f"Error deleting comment: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': str(e)}), 500
        
        flash(f'Error: {str(e)}', 'danger')
        return redirect(request.referrer or url_for('dashboard'))

    
@app.route('/class/<int:class_id>/create-assignment', methods=['GET', 'POST'])
@login_required
@teacher_required
def create_assignment(class_id):
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        due_date = request.form.get('due_date')
        due_time = request.form.get('due_time') or '23:59'
        points = request.form.get('points')
        assignment_type = None

        if not title:
            flash('Assignment title is required.', 'danger')
            return redirect(url_for('create_assignment', class_id=class_id))
        
        conn = get_db()
        
        try:
            # Get class info first for the notification
            class_info = conn.execute('SELECT * FROM classes WHERE id = ?', (class_id,)).fetchone()
            
            cursor = conn.execute('''
                INSERT INTO assignments (class_id, title, description, due_date, due_time, points, assignment_type, allow_submissions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (class_id, title, description, due_date, due_time, points, assignment_type, True))
            assignment_id = cursor.lastrowid
            
            files = request.files.getlist('assignment_files')
            uploaded_files = 0
            
            for file in files:
                if file and file.filename != '':
                    if allowed_file(file.filename):
                        filename = secure_filename(file.filename)
                        file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                        
                        unique_filename = f"{assignment_id}_{int(datetime.now().timestamp())}_{filename}"
                        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                        
                        file.save(file_path)
                        file_size = os.path.getsize(file_path)
                        
                        conn.execute('''
                            INSERT INTO assignment_files (assignment_id, file_path, file_name, file_type, file_size)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (assignment_id, unique_filename, filename, file_extension, file_size))
                        uploaded_files += 1
                    else:
                        flash(f'File type not allowed: {file.filename}', 'warning')
            
            # CREATE NOTIFICATIONS FOR ALL STUDENTS
            students = conn.execute('''
                SELECT student_id FROM enrollments WHERE class_id = ?
            ''', (class_id,)).fetchall()
            
            # Create notifications for all students about the new assignment
            for student in students:
                conn.execute('''
                    INSERT INTO notifications (user_id, title, message, type, related_id, related_type)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (student['student_id'], f'New Assignment: {title}',
                      f'New assignment posted in {class_info["title"]}',
                      'assignment', assignment_id, 'assignment'))
            
            conn.commit()
            
            if uploaded_files > 0:
                flash(f'Assignment created successfully with {uploaded_files} file(s)!', 'success')
            else:
                flash('Assignment created successfully!', 'success')
                
            return redirect(url_for('class_view', class_id=class_id))
            
        except Exception as e:
            conn.rollback()
            flash(f'Error creating assignment: {str(e)}', 'danger')
            return redirect(url_for('create_assignment', class_id=class_id))
        finally:
            conn.close()
    
    conn = get_db()
    class_info = conn.execute('SELECT * FROM classes WHERE id = ?', (class_id,)).fetchone()
    conn.close()
    
    if not class_info:
        flash('Class not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    return render_template('create_assignment.html', class_info=class_info)

@app.route('/assignment/<int:assignment_id>')
@login_required
def assignment_view(assignment_id):
    conn = get_db()
    
    assignment = conn.execute('''
        SELECT a.*, c.title as class_title, c.id as class_id, c.teacher_id,
               u.full_name as teacher_name, up.profile_picture
        FROM assignments a 
        JOIN classes c ON a.class_id = c.id 
        JOIN users u ON c.teacher_id = u.id
        LEFT JOIN user_profiles up ON u.id = up.user_id
        WHERE a.id = ?
    ''', (assignment_id,)).fetchone()
    
    if not assignment:
        flash('Assignment not found.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    if session['role'] == 'student':
        enrolled = conn.execute('SELECT * FROM enrollments WHERE class_id = ? AND student_id = ?',
                               (assignment['class_id'], session['user_id'])).fetchone()
        if not enrolled:
            flash('You are not enrolled in this class.', 'danger')
            conn.close()
            return redirect(url_for('dashboard'))
    elif session['role'] == 'teacher' and assignment['teacher_id'] != session['user_id']:
        flash('You do not have access to this assignment.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    past_due = is_past_due(assignment)
    
    # SIMPLIFIED LOGIC: If not past due, students can submit
    if past_due:
        can_submit = False
        submission_status = "closed"
        status_message = "Assignment is past due"
    else:
        can_submit = True
        submission_status = "active"
        status_message = "Accepting submissions"
    
    # Get assignment files
    assignment_files = conn.execute(
        'SELECT * FROM assignment_files WHERE assignment_id = ?', 
        (assignment_id,)
    ).fetchall()
    
    submission = None
    submission_files = []
    if session['role'] == 'student':
        submission = conn.execute(
            'SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?',
            (assignment_id, session['user_id'])
        ).fetchone()
        
        if submission:
            submission_files = conn.execute(
                'SELECT * FROM submission_files WHERE submission_id = ?',
                (submission['id'],)
            ).fetchall()
    
    submission_count = 0
    graded_count = 0
    pending_count = 0
    total_students = 0  # Initialize total_students
    
    if session['role'] == 'teacher':
        # Get all submissions for this assignment
        submissions = conn.execute(
            'SELECT * FROM submissions WHERE assignment_id = ?',
            (assignment_id,)
        ).fetchall()
        submission_count = len(submissions)
        
        # Count graded submissions
        graded_count = conn.execute(
            'SELECT COUNT(*) as count FROM submissions WHERE assignment_id = ? AND grade IS NOT NULL',
            (assignment_id,)
        ).fetchone()['count']
        pending_count = submission_count - graded_count
        
        # Get total number of students in the class
        total_students_result = conn.execute(
            'SELECT COUNT(*) as count FROM enrollments WHERE class_id = ?',
            (assignment['class_id'],)
        ).fetchone()
        total_students = total_students_result['count'] if total_students_result else 0
    else:
        # For students, get total students (optional - for display if needed)
        total_students_result = conn.execute(
            'SELECT COUNT(*) as count FROM enrollments WHERE class_id = ?',
            (assignment['class_id'],)
        ).fetchone()
        total_students = total_students_result['count'] if total_students_result else 0
    
    conn.close()
    
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    return render_template('assignment_view.html',
                         assignment=assignment,
                         assignment_files=assignment_files,
                         submission=submission,
                         submission_files=submission_files,
                         is_past_due=past_due,
                         can_submit=can_submit,
                         submission_status=submission_status,
                         status_message=status_message,
                         submission_count=submission_count,
                         graded_count=graded_count,
                         pending_count=pending_count,
                         total_students=total_students,  # Add this line
                         current_date=current_date)

@app.route('/assignment/<int:assignment_id>/edit', methods=['POST'])
@login_required
@teacher_required
def edit_assignment(assignment_id):
    conn = get_db()
    
    assignment = conn.execute('''
        SELECT a.*, c.teacher_id 
        FROM assignments a 
        JOIN classes c ON a.class_id = c.id 
        WHERE a.id = ? AND c.teacher_id = ?
    ''', (assignment_id, session['user_id'])).fetchone()
    
    if not assignment:
        flash('Assignment not found or access denied.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    title = request.form.get('title')
    description = request.form.get('description')
    due_date = request.form.get('due_date')
    due_time = request.form.get('due_time') or '23:59'
    points = request.form.get('points')
    assignment_type = request.form.get('assignment_type')
    
    if not title:
        flash('Assignment title is required.', 'danger')
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
    
    try:
        conn.execute('''
        UPDATE assignments 
        SET title = ?, description = ?, due_date = ?, due_time = ?, points = ?
        WHERE id = ?
        ''', (title, description, due_date, due_time, points, assignment_id))
        
        files_to_delete = request.form.getlist('delete_files')
        for file_id in files_to_delete:
            file_record = conn.execute('SELECT file_path FROM assignment_files WHERE id = ?', (file_id,)).fetchone()
            if file_record:
                try:
                    os.remove(os.path.join(app.config['UPLOAD_FOLDER'], file_record['file_path']))
                except OSError:
                    pass
                conn.execute('DELETE FROM assignment_files WHERE id = ?', (file_id,))
        
        files = request.files.getlist('assignment_files')
        for file in files:
            if file and file.filename != '':
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                    
                    unique_filename = f"{assignment_id}_{int(datetime.now().timestamp())}_{filename}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                    
                    file.save(file_path)
                    file_size = os.path.getsize(file_path)
                    
                    conn.execute('''
                        INSERT INTO assignment_files (assignment_id, file_path, file_name, file_type, file_size)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (assignment_id, unique_filename, filename, file_extension, file_size))
        
        conn.commit()
        flash('Assignment updated successfully!', 'success')
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
        
    except Exception as e:
        conn.rollback()
        flash(f'Error updating assignment: {str(e)}', 'danger')
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
    finally:
        conn.close()

@app.route('/assignment/<int:assignment_id>/student-submit', methods=['POST'])
@login_required
def student_submit_assignment(assignment_id):
    if session.get('role') != 'student':
        flash('Only students can submit assignments.', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db()
    
    assignment = conn.execute('''
        SELECT a.*, c.title as class_title 
        FROM assignments a 
        JOIN classes c ON a.class_id = c.id 
        WHERE a.id = ?
    ''', (assignment_id,)).fetchone()
    
    if not assignment:
        flash('Assignment not found.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    enrolled = conn.execute('SELECT * FROM enrollments WHERE class_id = ? AND student_id = ?',
                           (assignment['class_id'], session['user_id'])).fetchone()
    if not enrolled:
        flash('You are not enrolled in this class.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Check if assignment is past due
    past_due = is_past_due(assignment)
    
    if past_due:
        flash('❌ Assignment is past due. Submissions are closed.', 'danger')
        conn.close()
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
    
    comment = request.form.get('comment', '')
    
    try:
        existing_submission = conn.execute(
            'SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?',
            (assignment_id, session['user_id'])
        ).fetchone()
        
        # Get current files if updating
        current_files_count = 0
        files_to_delete = request.form.getlist('delete_submission_files')
        if existing_submission:
            # Count remaining files after deletions
            all_files = conn.execute(
                'SELECT id FROM submission_files WHERE submission_id = ?',
                (existing_submission['id'],)
            ).fetchall()
            current_files_count = len(all_files) - len(files_to_delete)
        
        # Get new files being uploaded
        files = request.files.getlist('submission_files')
        new_files_count = sum(1 for file in files if file and file.filename != '')
        
        # VALIDATION: Must have at least one file total (current + new)
        total_files = current_files_count + new_files_count
        if total_files == 0:
            flash('❌ Submission must include at least one file.', 'danger')
            conn.close()
            return redirect(url_for('assignment_view', assignment_id=assignment_id))
        
        if existing_submission:
            # UPDATE existing submission
            conn.execute('''
                UPDATE submissions 
                SET comment = ?, submitted_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (comment, existing_submission['id']))
            submission_id = existing_submission['id']
            
            # Delete old files if requested
            for file_id in files_to_delete:
                file_record = conn.execute(
                    'SELECT file_path FROM submission_files WHERE id = ? AND submission_id = ?',
                    (file_id, submission_id)
                ).fetchone()
                if file_record:
                    try:
                        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], file_record['file_path']))
                    except OSError:
                        pass
                    conn.execute('DELETE FROM submission_files WHERE id = ?', (file_id,))
            
            flash('✅ Submission updated successfully!', 'success')
        else:
            # CREATE new submission
            cursor = conn.execute('''
                INSERT INTO submissions (assignment_id, student_id, comment)
                VALUES (?, ?, ?)
            ''', (assignment_id, session['user_id'], comment))
            submission_id = cursor.lastrowid
            flash('✅ Assignment submitted!', 'success')
        
        # Upload new files
        uploaded_files = 0
        for file in files:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                
                unique_filename = f"submission_{submission_id}_{int(datetime.now().timestamp())}_{filename}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                
                file.save(file_path)
                file_size = os.path.getsize(file_path)
                
                conn.execute('''
                    INSERT INTO submission_files (submission_id, file_path, file_name, file_type, file_size)
                    VALUES (?, ?, ?, ?, ?)
                ''', (submission_id, unique_filename, filename, file_extension, file_size))
                uploaded_files += 1
        
        if uploaded_files > 0:
            flash(f'Added {uploaded_files} new file(s)!', 'info')
        
        conn.commit()
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
        
    except Exception as e:
        conn.rollback()
        flash(f'Error submitting assignment: {str(e)}', 'danger')
        return redirect(url_for('assignment_view', assignment_id=assignment_id))
    finally:
        conn.close()


@app.route('/submission-file/<int:file_id>/delete', methods=['POST'])
@login_required
def delete_submission_file(file_id):
    if session.get('role') != 'student':
        return jsonify({'success': False, 'error': 'Access denied'})
    
    conn = get_db()
    
    file_info = conn.execute('''
        SELECT sf.*, s.student_id, s.id as submission_id
        FROM submission_files sf
        JOIN submissions s ON sf.submission_id = s.id
        WHERE sf.id = ?
    ''', (file_id,)).fetchone()
    
    if not file_info or file_info['student_id'] != session['user_id']:
        conn.close()
        return jsonify({'success': False, 'error': 'File not found or access denied'})
    

    assignment = conn.execute('''
        SELECT a.* FROM assignments a
        JOIN submissions s ON a.id = s.assignment_id
        WHERE s.id = ?
    ''', (file_info['submission_id'],)).fetchone()
    
    if is_past_due(assignment):
        conn.close()
        return jsonify({'success': False, 'error': 'Cannot modify files after deadline'})

    file_count = conn.execute('''
        SELECT COUNT(*) as count FROM submission_files 
        WHERE submission_id = ?
    ''', (file_info['submission_id'],)).fetchone()['count']
    
    if file_count <= 1:
        conn.close()
        return jsonify({'success': False, 'error': 'Cannot delete the last file. Upload new files first.'})
    
    try:
        # Delete file from filesystem
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], file_info['file_path']))
        except OSError:
            pass
        
        # Delete file from database
        conn.execute('DELETE FROM submission_files WHERE id = ?', (file_id,))
        conn.commit()
        
        return jsonify({'success': True, 'message': 'File deleted successfully'})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

@app.route('/assignment/<int:assignment_id>/submissions')
@login_required
@teacher_required
def assignment_submissions(assignment_id):
    conn = get_db()
    
    assignment = conn.execute('''
        SELECT a.*, c.title as class_title, c.id as class_id 
        FROM assignments a 
        JOIN classes c ON a.class_id = c.id 
        WHERE a.id = ? AND c.teacher_id = ?
    ''', (assignment_id, session['user_id'])).fetchone()
    
    if not assignment:
        flash('Assignment not found or access denied.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # UPDATED QUERY TO INCLUDE PROFILE PICTURES
    submissions = conn.execute('''
        SELECT s.*, u.full_name, u.email, up.profile_picture
        FROM submissions s 
        JOIN users u ON s.student_id = u.id 
        LEFT JOIN user_profiles up ON u.id = up.user_id
        WHERE s.assignment_id = ? 
        ORDER BY s.submitted_at DESC
    ''', (assignment_id,)).fetchall()
    
    submissions_data = []
    for submission in submissions:
        submission_files = conn.execute('''
            SELECT * FROM submission_files WHERE submission_id = ? ORDER BY uploaded_at
        ''', (submission['id'],)).fetchall()
        
        submissions_data.append({
            'submission': submission,
            'files': submission_files
        })
    
    total_students = conn.execute('''
        SELECT COUNT(*) as count FROM enrollments 
        WHERE class_id = ?
    ''', (assignment['class_id'],)).fetchone()['count']
    
    graded_count = conn.execute('''
        SELECT COUNT(*) as count FROM submissions 
        WHERE assignment_id = ? AND grade IS NOT NULL
    ''', (assignment_id,)).fetchone()['count']
    
    pending_count = len(submissions_data) - graded_count
    
    conn.close()
    
    return render_template('assignment_submissions.html', 
                         assignment=assignment, 
                         submissions_data=submissions_data,
                         total_students=total_students,
                         graded_count=graded_count,
                         pending_count=pending_count)


@app.route('/assignment/submission/<int:submission_id>/details')
@login_required
@teacher_required
def submission_details(submission_id):
    conn = get_db()
    
    # Get submission details
    submission = conn.execute('''
        SELECT s.*, u.full_name 
        FROM submissions s 
        JOIN users u ON s.student_id = u.id 
        WHERE s.id = ?
    ''', (submission_id,)).fetchone()
    
    # Get submission files
    files = conn.execute('''
        SELECT * FROM submission_files WHERE submission_id = ?
    ''', (submission_id,)).fetchall()
    
    conn.close()
    
    return jsonify({
        'comment': submission['comment'],
        'feedback': submission['feedback'],
        'files': [dict(file) for file in files]
    })

@app.route('/submission/<int:submission_id>/grade', methods=['POST'])
@login_required
@teacher_required
def grade_submission(submission_id):
    grade = request.form.get('grade')
    feedback = request.form.get('feedback', '')
    
    if not grade:
        flash('Grade is required.', 'danger')
        return redirect(request.referrer or url_for('dashboard'))
    
    try:
        grade_value = float(grade)
        if grade_value < 0:
            flash('Grade cannot be negative.', 'danger')
            return redirect(request.referrer or url_for('dashboard'))
    except ValueError:
        flash('Invalid grade format.', 'danger')
        return redirect(request.referrer or url_for('dashboard'))
    
    conn = get_db()
    
    submission = conn.execute('''
        SELECT s.*, a.title, a.points, c.teacher_id, u.full_name as student_name
        FROM submissions s
        JOIN assignments a ON s.assignment_id = a.id
        JOIN classes c ON a.class_id = c.id
        JOIN users u ON s.student_id = u.id
        WHERE s.id = ? AND c.teacher_id = ?
    ''', (submission_id, session['user_id'])).fetchone()
    
    if not submission:
        flash('Submission not found or access denied.', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Check if already graded
    if submission['grade'] is not None:
        flash('This submission has already been graded.', 'warning')
        conn.close()
        return redirect(request.referrer or url_for('dashboard'))
    
    if submission['points'] and grade_value > submission['points']:
        flash(f'Grade cannot exceed assignment points ({submission["points"]}).', 'danger')
        conn.close()
        return redirect(request.referrer or url_for('dashboard'))
    
    # Grade the submission
    conn.execute('''
        UPDATE submissions 
        SET grade = ?, feedback = ?, graded_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (grade_value, feedback, submission_id))
    
    # Create notification for student
    conn.execute('''
        INSERT INTO notifications (user_id, title, message, type, related_id, related_type)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (submission['student_id'], 
          f'Assignment Graded: {submission["title"]}',
          f'Your submission for "{submission["title"]}" has been graded: {grade_value}{"/" + str(submission["points"]) if submission["points"] else ""}',
          'grade', submission['assignment_id'], 'assignment'))
    
    conn.commit()
    conn.close()
    
    flash(f'✅ Graded {submission["student_name"]}\'s submission!', 'success')
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/preview/<filename>')
@login_required
def preview_file(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=False)
    except FileNotFoundError:
        flash('File not found.', 'danger')
        return redirect(request.referrer or url_for('dashboard'))

@app.route('/download/<filename>')
@login_required
def download_file(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    except FileNotFoundError:
        flash('File not found.', 'danger')
        return redirect(request.referrer or url_for('dashboard'))

# Notification routes
@app.route('/notifications')
@login_required
def get_notifications():
    conn = get_db()
    
    unread_count = conn.execute(
        'SELECT COUNT(*) as count FROM notifications WHERE user_id = ? AND is_read = 0',
        (session['user_id'],)
    ).fetchone()['count']
    
    notifications = conn.execute('''
        SELECT * FROM notifications 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT 10
    ''', (session['user_id'],)).fetchall()
    
    conn.close()
    
    return jsonify({
        'unread_count': unread_count,
        'notifications': [dict(notification) for notification in notifications]
    })

@app.route('/notifications/mark-read', methods=['POST'])
@login_required
def mark_notifications_read():
    conn = get_db()
    conn.execute(
        'UPDATE notifications SET is_read = 1 WHERE user_id = ?',
        (session['user_id'],)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# Profile routes
@app.route('/profile')
@login_required
def profile():
    conn = get_db()
    
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    profile = conn.execute('SELECT * FROM user_profiles WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    conn.close()
    
    return render_template('profile.html', user=user, profile=profile)
@app.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    bio = request.form.get('bio')
    remove_profile_picture = request.form.get('remove_profile_picture') == 'true'
    
    conn = get_db()
    
    try:
        # Update user info
        conn.execute('UPDATE users SET full_name = ?, email = ? WHERE id = ?',
                    (full_name, email, session['user_id']))
        
        profile_picture = None
        
        # Handle file upload
        if 'profile_picture' in request.files:
            file = request.files['profile_picture']
            if file and file.filename != '' and allowed_profile_image(file.filename):
                filename = secure_filename(file.filename)
                file_extension = filename.rsplit('.', 1)[1].lower()
                unique_filename = f"{session['user_id']}_{int(datetime.now().timestamp())}.{file_extension}"
                file_path = os.path.join('static/uploads/profiles', unique_filename)
                file.save(file_path)
                profile_picture = unique_filename
        
        # Get current profile
        profile = conn.execute('SELECT * FROM user_profiles WHERE user_id = ?', (session['user_id'],)).fetchone()
        
        if profile:
            # If checkbox is checked, remove profile picture
            if remove_profile_picture:
                # Delete the old picture file if it exists
                if profile['profile_picture']:
                    old_file_path = os.path.join('static/uploads/profiles', profile['profile_picture'])
                    try:
                        if os.path.exists(old_file_path):
                            os.remove(old_file_path)
                    except Exception as e:
                        print(f"Error deleting old profile picture: {e}")
                
                # Update with NULL for profile_picture
                conn.execute('''
                    UPDATE user_profiles 
                    SET bio = ?, profile_picture = NULL, updated_at = CURRENT_TIMESTAMP 
                    WHERE user_id = ?
                ''', (bio, session['user_id']))
            
            # If new picture uploaded, update with new picture
            elif profile_picture:
                # Delete old picture if exists
                if profile['profile_picture']:
                    old_file_path = os.path.join('static/uploads/profiles', profile['profile_picture'])
                    try:
                        if os.path.exists(old_file_path):
                            os.remove(old_file_path)
                    except Exception as e:
                        print(f"Error deleting old profile picture: {e}")
                
                conn.execute('''
                    UPDATE user_profiles 
                    SET bio = ?, profile_picture = ?, updated_at = CURRENT_TIMESTAMP 
                    WHERE user_id = ?
                ''', (bio, profile_picture, session['user_id']))
            
            # Just update bio if no picture changes
            else:
                conn.execute('''
                    UPDATE user_profiles 
                    SET bio = ?, updated_at = CURRENT_TIMESTAMP 
                    WHERE user_id = ?
                ''', (bio, session['user_id']))
        
        # Create new profile if doesn't exist (but don't set picture if remove is checked)
        else:
            if not remove_profile_picture:  # Only set picture if not removing
                conn.execute('''
                    INSERT INTO user_profiles (user_id, bio, profile_picture)
                    VALUES (?, ?, ?)
                ''', (session['user_id'], bio, profile_picture))
            else:
                conn.execute('''
                    INSERT INTO user_profiles (user_id, bio, profile_picture)
                    VALUES (?, ?, NULL)
                ''', (session['user_id'], bio))
        
        conn.commit()
        
        # Update session
        session['full_name'] = full_name
        session['email'] = email
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
        
    except Exception as e:
        conn.rollback()
        flash(f'Error updating profile: {str(e)}', 'danger')
        return redirect(url_for('profile'))
    finally:
        conn.close()

@app.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if new_password != confirm_password:
        flash('New passwords do not match.', 'danger')
        return redirect(url_for('profile'))
    
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if not check_password_hash(user['password'], current_password):
        flash('Current password is incorrect.', 'danger')
        conn.close()
        return redirect(url_for('profile'))
    
    hashed_password = generate_password_hash(new_password)
    conn.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_password, session['user_id']))
    conn.commit()
    conn.close()
    
    flash('Password changed successfully!', 'success')
    return redirect(url_for('profile'))

# Settings routes
@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/settings/notifications', methods=['POST'])
@login_required
def update_notification_settings():
    flash('Notification preferences updated!', 'success')
    return redirect(url_for('settings'))

@app.route('/settings/appearance', methods=['POST'])
@login_required
def update_appearance_settings():
    flash('Appearance settings updated!', 'success')
    return redirect(url_for('settings'))



@app.route('/notifications/clear-all', methods=['POST'])
@login_required
def clear_all_notifications():
    conn = get_db()
    try:
        # DELETE all notifications for the user
        conn.execute(
            'DELETE FROM notifications WHERE user_id = ?',
            (session['user_id'],)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
