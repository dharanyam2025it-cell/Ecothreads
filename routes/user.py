import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from models.db import get_db
from models.waste import WasteModel
from models.user import UserModel
from models.pickup import PickupModel
from models.notification import NotificationModel
from ai.recycler_matching import AIRecyclerMatcher
from routes.auth import login_required, role_required

user_bp = Blueprint('user', __name__, url_prefix='/user')

@user_bp.route('/dashboard')
@login_required
@role_required('user')
def dashboard():
    db = get_db()
    user_id = session.get('user_id')
    user = UserModel.find_by_id(db, user_id)
    
    submissions = WasteModel.get_by_user(db, user_id)
    
    # Calculate stats
    total_waste_submitted = sum(s.get('weight', 0) for s in submissions)
    total_collected = sum(s.get('weight', 0) for s in list(submissions) if s.get('status') in ['Collected', 'Processed'])
    pending_count = len([s for s in submissions if s.get('status') in ['Submitted', 'Recycler Matched', 'Pickup Accepted', 'Pickup Scheduled']])
    reward_points = user.get('reward_points', 0) if user else 0

    # Recent submissions (last 5)
    recent_submissions = submissions[:5]

    # Category chart stats
    cat_counts = {}
    for s in submissions:
        cat = s.get('category', 'Other')
        cat_counts[cat] = cat_counts.get(cat, 0) + float(s.get('weight', 0))

    return render_template('user/dashboard.html',
                           user=user,
                           submissions=recent_submissions,
                           total_submitted=round(total_waste_submitted, 1),
                           total_collected=round(total_collected, 1),
                           pending_count=pending_count,
                           reward_points=reward_points,
                           cat_labels=list(cat_counts.keys()),
                           cat_values=list(cat_counts.values()))

@user_bp.route('/submit-waste', methods=['GET', 'POST'])
@login_required
@role_required('user')
def submit_waste():
    if request.method == 'POST':
        category = request.form.get('category')
        weight = request.form.get('weight')
        quantity = request.form.get('quantity', 1)
        condition = request.form.get('condition')
        location = request.form.get('location')
        description = request.form.get('description', '')
        
        # Image upload handling
        image_url = '/static/images/default_textile.jpg'
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(f"waste_{session['user_id']}_{file.filename}")
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(upload_path)
                image_url = f"/uploads/{filename}"

        db = get_db()
        waste_doc = WasteModel.create_submission(
            db=db,
            user_id=session['user_id'],
            category=category,
            weight=weight,
            quantity=quantity,
            condition=condition,
            location=location,
            description=description,
            image_url=image_url
        )

        # Execute AI Recycler Matching
        top_matches = AIRecyclerMatcher.get_matches_for_waste(db, waste_doc)
        
        # Update submission with recommendations
        db.waste_submissions.update_one(
            {'waste_id': waste_doc['waste_id']},
            {
                '$set': {
                    'ai_recommendations': top_matches,
                    'status': 'Recycler Matched' if top_matches else 'Submitted'
                }
            }
        )

        # Add Reward Points (+10 points for submission)
        UserModel.add_reward_points(db, session['user_id'], 10, f"Submitted textile waste batch #{waste_doc['waste_id']}")

        # Notify Admin & User
        NotificationModel.create_notification(
            db, session['user_id'],
            "Waste Submitted Successfully!",
            f"Your waste ID {waste_doc['waste_id']} was submitted. +10 Reward Points added!",
            "success"
        )
        NotificationModel.create_notification(
            db, "admin",
            "New Waste Submission",
            f"User submitted {weight} kg of {category} in {location} ({waste_doc['waste_id']}).",
            "info"
        )

        flash(f"Waste submission created! Waste ID: {waste_doc['waste_id']}. AI matched top {len(top_matches)} recyclers!", 'success')
        return redirect(url_for('user.waste_detail', waste_id=waste_doc['waste_id']))

    return render_template('user/submit_waste.html')

@user_bp.route('/my-waste')
@login_required
@role_required('user')
def my_waste():
    db = get_db()
    submissions = WasteModel.get_by_user(db, session['user_id'])
    return render_template('user/my_waste.html', submissions=submissions)

@user_bp.route('/waste/<waste_id>')
@login_required
@role_required('user')
def waste_detail(waste_id):
    db = get_db()
    waste = WasteModel.get_by_id(db, waste_id)
    if not waste or waste.get('user_id') != str(session['user_id']):
        flash('Waste submission not found.', 'danger')
        return redirect(url_for('user.dashboard'))

    pickup = PickupModel.get_by_waste_id(db, waste['waste_id'])
    return render_template('user/waste_detail.html', waste=waste, pickup=pickup)

@user_bp.route('/rewards')
@login_required
@role_required('user')
def rewards():
    db = get_db()
    user_id = session['user_id']
    user = UserModel.find_by_id(db, user_id)
    history = UserModel.get_reward_history(db, user_id)
    return render_template('user/rewards.html', user=user, history=history)

@user_bp.route('/impact')
@login_required
@role_required('user')
def impact():
    db = get_db()
    user_id = session['user_id']
    submissions = WasteModel.get_by_user(db, user_id)
    
    total_kg = sum(float(s.get('weight', 0)) for s in submissions)
    recycled_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Recycle')
    reused_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Reuse')
    repaired_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Repair')
    
    # Environmental impact calculations
    co2_saved = round(total_kg * 3.6, 1) # ~3.6 kg CO2 saved per kg recycled textile
    water_saved = round(total_kg * 1250, 0) # ~1250 Liters saved per kg

    return render_template('user/impact.html',
                           total_kg=round(total_kg, 1),
                           recycled_kg=round(recycled_kg, 1),
                           reused_kg=round(reused_kg, 1),
                           repaired_kg=round(repaired_kg, 1),
                           co2_saved=co2_saved,
                           water_saved=int(water_saved))

@user_bp.route('/notifications')
@login_required
@role_required('user')
def notifications():
    db = get_db()
    notifs = NotificationModel.get_for_recipient(db, session['user_id'], role='user')
    return render_template('user/notifications.html', notifications=notifs)
