from flask import Flask, render_template, url_for, flash, redirect, request, abort
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from models import db, User, Event, Registration
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = '5791628bb0b13ce0c676dfde280ba245' # Use env var in prod
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route("/")
@app.route("/home")
def home():
    events = Event.query.filter_by(status='open').order_by(Event.date_time.asc()).limit(5).all()
    return render_template('index.html', events=events)

@app.route("/events")
def events():
    events = Event.query.filter(Event.status != 'cancelled').order_by(Event.date_time.asc()).all()
    return render_template('events.html', events=events, title='Upcoming Events')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        department = request.form.get('department')
        year = request.form.get('year')
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, email=email, password=hashed_password, department=department, year=year)
        try:
            db.session.add(user)
            db.session.commit()
            flash('Your account has been created! You can now log in', 'success')
            return redirect(url_for('login'))
        except Exception:
            flash('Error creating account. Email may already act exist.', 'danger')
            return redirect(url_for('register'))
    return render_template('register.html', title='Register')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            next_page = request.args.get('next')
            if user.role == 'admin':
                return redirect(next_page) if next_page else redirect(url_for('admin_dashboard'))
            else:
                return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login')

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    my_registrations = Registration.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', title='Student Dashboard', registrations=my_registrations)

# --- Admin Routes ---

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        abort(403)
    events = Event.query.all()
    return render_template('admin_dashboard.html', title='Admin Dashboard', events=events)

@app.route("/admin/event/new", methods=['GET', 'POST'])
@login_required
def new_event():
    if current_user.role != 'admin':
        abort(403)
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date_str = request.form.get('date_time') # Expecting YYYY-MM-DDTHH:MM format
        try:
            date_time = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
             # Fallback or error handling if format is different (e.g. without T)
             date_time = datetime.strptime(date_str, '%Y-%m-%dT%H:%M') 

        venue = request.form.get('venue')
        category = request.form.get('category')
        max_participants = int(request.form.get('max_participants'))
        
        event = Event(title=title, description=description, date_time=date_time, 
                      venue=venue, category=category, max_participants=max_participants)
        db.session.add(event)
        db.session.commit()
        flash('Event created!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('create_event.html', title='New Event', legend='New Event')

@app.route("/admin/event/<int:event_id>/update", methods=['GET', 'POST'])
@login_required
def update_event(event_id):
    if current_user.role != 'admin':
        abort(403)
    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        event.title = request.form.get('title')
        event.description = request.form.get('description')
        date_str = request.form.get('date_time')
        event.date_time = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        event.venue = request.form.get('venue')
        event.category = request.form.get('category')
        event.max_participants = int(request.form.get('max_participants'))
        event.status = request.form.get('status')
        db.session.commit()
        flash('Event updated!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('create_event.html', title='Update Event', event=event, legend='Update Event')

@app.route("/admin/event/<int:event_id>/delete", methods=['POST'])
@login_required
def delete_event(event_id):
    if current_user.role != 'admin':
        abort(403)
    event = Event.query.get_or_404(event_id)
    # Optional: Delete registrations first or use cascade
    Registration.query.filter_by(event_id=event.id).delete() 
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/event/<int:event_id>/registrations")
@login_required
def event_registrations(event_id):
    if current_user.role != 'admin':
        abort(403)
    event = Event.query.get_or_404(event_id)
    registrations = Registration.query.filter_by(event_id=event_id).all()
    return render_template('event_registrations.html', title='Registrations', event=event, registrations=registrations)

# --- Event Actions ---

@app.route("/event/<int:event_id>")
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    is_registered = False
    if current_user.is_authenticated:
        reg = Registration.query.filter_by(user_id=current_user.id, event_id=event_id).first()
        if reg:
            is_registered = True
    return render_template('event_detail.html', title=event.title, event=event, is_registered=is_registered)

@app.route("/event/<int:event_id>/register", methods=['POST'])
@login_required
def register_event(event_id):
    if current_user.role == 'admin':
        flash('Admins cannot register for events', 'warning')
        return redirect(url_for('event_detail', event_id=event_id))
        
    event = Event.query.get_or_404(event_id)
    # Check if full
    current_count = Registration.query.filter_by(event_id=event_id).count()
    if current_count >= event.max_participants:
         flash('Event is full!', 'danger')
         return redirect(url_for('event_detail', event_id=event_id))
         
    # Check if already registered
    existing = Registration.query.filter_by(user_id=current_user.id, event_id=event_id).first()
    if existing:
        flash('You are already registered.', 'info')
    else:
        reg = Registration(user_id=current_user.id, event_id=event_id)
        db.session.add(reg)
        db.session.commit()
        flash('Successfully registered for the event!', 'success')
    
    return redirect(url_for('dashboard'))

# --- DB Setup ---
def init_db():
    with app.app_context():
        db.create_all()
        # Create Admin if not exists
        admin = User.query.filter_by(email='admin@college.com').first()
        if not admin:
            hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin = User(username='SystemAdmin', email='admin@college.com', 
                         password=hashed_pw, role='admin')
            db.session.add(admin)
            db.session.commit()
            print("Admin created: admin@college.com / admin123")
        else:
            print("Admin already exists")

if __name__ == '__main__':
    if not os.path.exists('site.db'):
        init_db()
    else:
         # Always check/ensure admin exists on startup
         init_db()
         
    app.run(debug=True)
