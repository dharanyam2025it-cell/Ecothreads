from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.db import get_db
from models.waste import WasteModel
from models.recycler import RecyclerModel
from models.user import UserModel
from models.pickup import PickupModel
from models.notification import NotificationModel
from routes.auth import login_required, role_required
from datetime import datetime

recycler_bp = Blueprint('recycler', __name__, url_prefix='/recycler')

@recycler_bp.route('/dashboard')
@login_required
@role_required('recycler')
def dashboard():
    db = get_db()
    recycler_id = session.get('user_id')
    recycler = UserModel.find_by_id(db, recycler_id)
    
    # Get all waste submissions
    all_waste = WasteModel.get_all(db)
    
    # Filter waste matched to this recycler or relevant to accepted materials
    matched_waste = []
    for w in all_waste:
        recs = w.get('ai_recommendations', [])
        is_matched = any(r.get('recycler_id') == str(recycler_id) for r in recs)
        if is_matched or w.get('matched_recycler_id') == str(recycler_id):
            matched_waste.append(w)

    my_pickups = PickupModel.get_by_recycler(db, recycler_id)
    
    pending_pickups = [p for p in my_pickups if p.get('status') in ['Requested', 'Accepted']]
    scheduled_pickups = [p for p in my_pickups if p.get('status') == 'Pickup Scheduled']
    completed_pickups = [p for p in my_pickups if p.get('status') in ['Collected', 'Completed']]

    return render_template('recycler/dashboard.html',
                           recycler=recycler,
                           available_count=len(matched_waste),
                           pending_count=len(pending_pickups),
                           scheduled_count=len(scheduled_pickups),
                           completed_count=len(completed_pickups),
                           matched_waste=matched_waste[:6],
                           my_pickups=my_pickups[:6])

@recycler_bp.route('/available-waste')
@login_required
@role_required('recycler')
def available_waste():
    db = get_db()
    recycler_id = session.get('user_id')
    recycler = UserModel.find_by_id(db, recycler_id)
    
    all_waste = WasteModel.get_all(db)
    
    # Filter for waste available to accept
    relevant_waste = []
    for w in all_waste:
        # Check if matched or status is Submitted / Recycler Matched
        if w.get('status') in ['Submitted', 'Recycler Matched']:
            relevant_waste.append(w)

    return render_template('recycler/available_waste.html', waste_list=relevant_waste, recycler=recycler)

@recycler_bp.route('/accept-pickup/<waste_id>', methods=['POST'])
@login_required
@role_required('recycler')
def accept_pickup(waste_id):
    db = get_db()
    recycler_id = session.get('user_id')
    recycler = UserModel.find_by_id(db, recycler_id)
    
    waste = WasteModel.get_by_id(db, waste_id)
    if not waste:
        flash('Waste submission not found.', 'danger')
        return redirect(url_for('recycler.available_waste'))

    # Update Waste status
    WasteModel.update_status(
        db, waste_id, status='Pickup Accepted',
        matched_recycler_id=recycler_id,
        matched_recycler_name=recycler.get('name')
    )

    # Create Pickup Request record
    PickupModel.create_request(
        db, waste_id=waste_id,
        user_id=waste.get('user_id'),
        recycler_id=recycler_id,
        recycler_name=recycler.get('name')
    )

    # Send Notification to User
    NotificationModel.create_notification(
        db, waste.get('user_id'),
        "Pickup Request Accepted!",
        f"{recycler.get('name')} accepted your textile waste pickup request ({waste_id}).",
        "info"
    )

    flash(f"Pickup request for {waste_id} accepted successfully! Now schedule the pickup date.", 'success')
    return redirect(url_for('recycler.pickups'))

@recycler_bp.route('/schedule-pickup/<waste_id>', methods=['POST'])
@login_required
@role_required('recycler')
def schedule_pickup(waste_id):
    scheduled_date = request.form.get('scheduled_date')
    notes = request.form.get('notes', '')

    db = get_db()
    waste = WasteModel.get_by_id(db, waste_id)
    
    # Update Waste & Pickup model status
    WasteModel.update_status(db, waste_id, status='Pickup Scheduled')
    PickupModel.update_pickup_schedule(db, waste_id, scheduled_date=scheduled_date, notes=notes)

    # Notify user
    NotificationModel.create_notification(
        db, waste.get('user_id'),
        "Pickup Scheduled!",
        f"Pickup for waste ID {waste_id} scheduled for {scheduled_date}.",
        "success"
    )

    flash(f"Pickup scheduled for {scheduled_date}.", 'success')
    return redirect(url_for('recycler.pickups'))

@recycler_bp.route('/mark-collected/<waste_id>', methods=['POST'])
@login_required
@role_required('recycler')
def mark_collected(waste_id):
    processing_type = request.form.get('processing_type', 'Recycle') # Reuse, Repair, Recycle

    db = get_db()
    waste = WasteModel.get_by_id(db, waste_id)
    
    # Update Waste status to Collected and Processed
    WasteModel.update_status(db, waste_id, status='Collected', processing_type=processing_type)
    PickupModel.mark_collected_and_processed(db, waste_id, processing_type=processing_type)

    # Reward user (+20 points for collection)
    UserModel.add_reward_points(
        db, waste.get('user_id'), 20,
        f"Textile waste #{waste_id} collected & processed for {processing_type}"
    )

    # Notify User & Admin
    NotificationModel.create_notification(
        db, waste.get('user_id'),
        "Waste Collected & Reward Points Added!",
        f"Your textile waste {waste_id} was successfully collected and set for {processing_type}! +20 Reward Points added.",
        "success"
    )

    flash(f"Waste {waste_id} marked as Collected and set for {processing_type}. +20 reward points awarded to user!", 'success')
    return redirect(url_for('recycler.pickups'))

@recycler_bp.route('/pickups')
@login_required
@role_required('recycler')
def pickups():
    db = get_db()
    my_pickups = PickupModel.get_by_recycler(db, session['user_id'])
    
    # Enrich with waste info
    enriched_pickups = []
    for p in my_pickups:
        w = WasteModel.get_by_id(db, p['waste_id'])
        enriched_pickups.append({'pickup': p, 'waste': w})

    return render_template('recycler/pickups.html', pickups=enriched_pickups)
