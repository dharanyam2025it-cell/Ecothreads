from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from functools import wraps
from models.user import UserModel
from models.recycler import RecyclerModel
from models.db import get_db
from config import Config

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in first.', 'warning')
                return redirect(url_for('auth.login'))
            user_role = session.get('role')
            if user_role not in roles:
                flash('Access denied: Unauthorized role.', 'danger')
                if user_role == 'admin':
                    return redirect(url_for('admin.dashboard'))
                elif user_role == 'recycler':
                    return redirect(url_for('recycler.dashboard'))
                else:
                    return redirect(url_for('user.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        db = get_db()
        user = UserModel.find_by_email(db, email)
        
        if user and UserModel.verify_password(user, password):
            # Check recycler approval status
            if user.get('role') == 'recycler' and user.get('status') == 'pending':
                flash('Your Recycler/NGO registration is pending Admin approval. You will be notified once activated.', 'info')
                return redirect(url_for('auth.login'))
            
            session['user_id'] = user['_id']
            session['name'] = user.get('name')
            session['email'] = user.get('email')
            session['role'] = user.get('role')
            session['user_type'] = user.get('user_type') or user.get('org_type') or ('Household' if user.get('role') == 'user' else '')

            flash(f"Welcome back, {user.get('name')}!", 'success')
            
            if user.get('role') == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user.get('role') == 'recycler':
                return redirect(url_for('recycler.dashboard'))
            else:
                return redirect(url_for('user.dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        user_type = request.form.get('user_type', 'Household')
        location = request.form.get('location', 'Tiruppur')

        db = get_db()
        user, err = UserModel.create_user(db, name, email, password, role='user', user_type=user_type, phone=phone, location=location)
        
        if err:
            flash(err, 'danger')
        else:
            flash('Registration successful! Please log in with your credentials.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/recycler-register', methods=['GET', 'POST'])
def recycler_register():
    if request.method == 'POST':
        org_name = request.form.get('org_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        org_type = request.form.get('org_type', 'Recycler')
        accepted_materials = request.form.getlist('accepted_materials')
        max_capacity = request.form.get('max_capacity', 1000)
        location = request.form.get('location', 'Tiruppur')
        password = request.form.get('password')

        db = get_db()
        recycler, err = RecyclerModel.create_recycler(
            db, org_name, email, password, phone, org_type, accepted_materials, max_capacity, location
        )

        if err:
            flash(err, 'danger')
        else:
            flash('Recycler/NGO application submitted successfully! Your account will be active once approved by System Admin.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('auth/recycler_register.html')

@auth_bp.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        db = get_db()
        # Verify against admin email or database admin
        if email.lower() == Config.ADMIN_EMAIL.lower() and password == Config.ADMIN_PASSWORD:
            # Check or ensure admin user exists in DB
            admin_user = UserModel.find_by_email(db, email)
            if not admin_user:
                admin_user, _ = UserModel.create_user(db, Config.ADMIN_NAME, email, password, role='admin', user_type='System Admin')

            session['user_id'] = admin_user['_id']
            session['name'] = admin_user.get('name')
            session['email'] = admin_user.get('email')
            session['role'] = 'admin'
            session['user_type'] = 'System Admin'
            
            flash('Admin access granted.', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')

    return render_template('auth/admin_login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
