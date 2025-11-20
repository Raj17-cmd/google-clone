# app/routes.py 

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from .models import User
from . import db
from itsdangerous import URLSafeTimedSerializer

main = Blueprint('main', __name__)

# The secret key and salt should be kept the same
s = URLSafeTimedSerializer('my-google-project-2025-raaj17-secure!@#987654321')  # Koi bhi strong key daal sakte h


@main.route('/')
def index():
    return render_template('google_login.html')


@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        flash('Invalid username or password', 'danger')
    return render_template('google_login.html')


@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm = request.form.get('confirm_password', '')

        if password != confirm:
            flash('Passwords do not match!', 'danger')
            return render_template('google_register.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken!', 'danger')
            return render_template('google_register.html')

        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('main.login'))

    return render_template('google_register.html')


@main.route('/dashboard')
@login_required
def dashboard():
    return render_template('google_home.html')


@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('main.index'))


# FORGOT PASSWORD 
@main.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        username = request.form['username']
        user = User.query.filter_by(username=username).first()
        if user:
            token = s.dumps({'username': username}, salt='raaj17-reset-salt')
            link = url_for('main.reset_password', token=token, _external=True)
            print("\n" + "="*80)
            print("PASSWORD RESET LINK (Copy & Paste in browser):")
            print(link)
            print("="*80 + "\n")
            flash('Check terminal for your password reset link!', 'info')
        else:
            flash('Username not found!', 'danger')
    return render_template('forgot_password.html')


# RESET PASSWORD 
@main.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        data = s.loads(token, salt='raaj17-reset-salt', max_age=1800)
    except:
        flash('Invalid or expired link!', 'danger')
        return redirect(url_for('main.login'))

    if request.method == 'POST':
        password = request.form['password']
        confirm_password = request.form['confirm_password']   

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('reset_password.html')

        user = User.query.filter_by(username=data['username']).first()
        user.set_password(password)
        db.session.commit()
        flash('Password changed successfully! Now login.', 'success')
        return redirect(url_for('main.login'))

    return render_template('reset_password.html')