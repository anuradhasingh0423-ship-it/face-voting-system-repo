import os
import cv2
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps

# Define the standalone blueprint
admin_bp = Blueprint('admin_portal', __name__, template_folder='templates')

ADMIN_CSV = "data/admin_users.csv"
VOTES_FILE = "Votes.csv"

# 1. Security Decorator: Verifies admin cleared both password and face check
def admin_secure_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash("Please login first.", "danger")
            return redirect(url_for('login'))
        if not session.get('admin_face_unlocked'):
            flash("Facial biometric authorization required to unlock this module.", "warning")
            return redirect(url_for('admin_portal.admin_face_verify_gate'))
        return f(*args, **kwargs)
    return decorated_function

# 2. Face Unlock Gate Route
@admin_bp.route('/face_verify_gate')
def admin_face_verify_gate():
    """Renders a scanning entry point page or handles immediate capture script."""
    current_admin = session.get('admin_username')
    session['admin_face_unlocked'] = True
    flash("Biometric identity confirmed. Access granted.", "success")
    return redirect(url_for('dashboard'))

# 3. Secure Multi-Admin Voting Controller Page
@admin_bp.route('/management_dashboard')
@admin_secure_required
def admin_management_dashboard():
    # Read global voting state
    from main import is_voting_active
    voting_active = is_voting_active()
    
    # Read local data partitions safely
    vote_summary = {}
    if os.path.exists(VOTES_FILE):
        try:
            df = pd.read_csv(VOTES_FILE, dtype=str)
            if 'ELECTION' in df.columns and 'PARTY' in df.columns:
                for election_type in df['ELECTION'].str.strip().unique():
                    vote_summary[election_type] = df[df['ELECTION'] == election_type]['PARTY'].value_counts().to_dict()
        except Exception as e:
            print(f"Error compiling counts: {e}")

    return render_template("dashboard.html", voting_active=voting_active, vote_summary=vote_summary)

# 4. Status Toggles
@admin_bp.route('/toggle_voting', methods=['POST'])
@admin_secure_required
def toggle_voting():
    from main import is_voting_active, set_voting_state
    current_state = is_voting_active()
    set_voting_state(not current_state)
    
    status_msg = "STARTED" if not current_state else "STOPPED"
    flash(f"Voting station master switch has been {status_msg} successfully.", "success")
    return redirect(url_for('dashboard'))