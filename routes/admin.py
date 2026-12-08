import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, Response
from models.db import get_db
from models.user import UserModel
from models.waste import WasteModel
from models.recycler import RecyclerModel
from models.pickup import PickupModel
from models.notification import NotificationModel
from ai.analytics import AIWasteAnalytics
from ai.pickup_prediction import AIPickupPredictor
from routes.auth import login_required, role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    db = get_db()
    
    total_users = db.users.count_documents({'role': 'user'})
    total_recyclers = db.users.count_documents({'role': 'recycler', 'status': {'$in': ['approved', 'active']}})
    pending_recyclers = db.users.count_documents({'role': 'recycler', 'status': 'pending'})
    
    submissions = WasteModel.get_all(db)
    total_waste_kg = sum(float(s.get('weight', 0)) for s in submissions)
    collected_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('status') in ['Collected', 'Processed'])
    pending_pickups = len([s for s in submissions if s.get('status') in ['Submitted', 'Recycler Matched', 'Pickup Accepted', 'Pickup Scheduled']])
    
    recycled_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Recycle')
    reused_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Reuse')
    repaired_kg = sum(float(s.get('weight', 0)) for s in submissions if s.get('processing_type') == 'Repair')

    # Get predictions preview
    predictions = AIPickupPredictor.generate_regional_predictions(db)

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_recyclers=total_recyclers,
                           pending_recyclers=pending_recyclers,
                           total_waste_kg=round(total_waste_kg, 1),
                           collected_kg=round(collected_kg, 1),
                           pending_pickups=pending_pickups,
                           recycled_kg=round(recycled_kg, 1),
                           reused_kg=round(reused_kg, 1),
                           repaired_kg=round(repaired_kg, 1),
                           recent_submissions=submissions[:6],
                           top_predictions=predictions[:3])

@admin_bp.route('/users')
@login_required
@role_required('admin')
def users():
    db = get_db()
    all_users = list(db.users.find({'role': 'user'}).sort('created_at', -1))
    for u in all_users:
        u['_id'] = str(u['_id'])
    return render_template('admin/users.html', users=all_users)

@admin_bp.route('/recyclers')
@login_required
@role_required('admin')
def recyclers():
    db = get_db()
    recyclers_list = RecyclerModel.get_all(db)
    return render_template('admin/recyclers.html', recyclers=recyclers_list)

@admin_bp.route('/approve-recycler/<user_id>', methods=['POST'])
@login_required
@role_required('admin')
def approve_recycler(user_id):
    db = get_db()
    RecyclerModel.update_approval_status(db, user_id, 'approved')
    
    NotificationModel.create_notification(
        db, user_id,
        "Account Approved!",
        "Your Recycler/NGO account has been approved by Admin! You can now access available waste marketplace.",
        "success"
    )

    flash('Recycler account approved successfully.', 'success')
    return redirect(url_for('admin.recyclers'))

@admin_bp.route('/deactivate-recycler/<user_id>', methods=['POST'])
@login_required
@role_required('admin')
def deactivate_recycler(user_id):
    db = get_db()
    RecyclerModel.update_approval_status(db, user_id, 'deactivated')
    flash('Recycler account deactivated.', 'warning')
    return redirect(url_for('admin.recyclers'))

@admin_bp.route('/waste')
@login_required
@role_required('admin')
def waste():
    db = get_db()
    category = request.args.get('category')
    status = request.args.get('status')
    location = request.args.get('location')

    filters = {}
    if category: filters['category'] = category
    if status: filters['status'] = status
    if location: filters['location'] = location

    submissions = WasteModel.get_all(db, filters=filters)
    return render_template('admin/waste.html', submissions=submissions, selected_cat=category, selected_status=status, selected_loc=location)

@admin_bp.route('/delete-waste/<waste_id>', methods=['POST'])
@login_required
@role_required('admin')
def delete_waste(waste_id):
    db = get_db()
    db.waste_submissions.delete_one({'waste_id': waste_id})
    flash(f"Waste submission {waste_id} deleted.", 'info')
    return redirect(url_for('admin.waste'))

@admin_bp.route('/pickups')
@login_required
@role_required('admin')
def pickups():
    db = get_db()
    all_pickups = PickupModel.get_all(db)
    enriched = []
    for p in all_pickups:
        w = WasteModel.get_by_id(db, p['waste_id'])
        u = UserModel.find_by_id(db, p['user_id'])
        enriched.append({'pickup': p, 'waste': w, 'user': u})
    return render_template('admin/pickups.html', pickups=enriched)

@admin_bp.route('/analytics')
@login_required
@role_required('admin')
def analytics():
    db = get_db()
    data = AIWasteAnalytics.generate_full_analytics(db)
    return render_template('admin/analytics.html', analytics_data=data)

@admin_bp.route('/predictions')
@login_required
@role_required('admin')
def predictions():
    db = get_db()
    pred_list = AIPickupPredictor.generate_regional_predictions(db)
    return render_template('admin/predictions.html', predictions=pred_list)

@admin_bp.route('/map')
@login_required
@role_required('admin')
def map_view():
    return render_template('admin/map.html')

@admin_bp.route('/reports')
@login_required
@role_required('admin')
def reports():
    db = get_db()
    data = AIWasteAnalytics.generate_full_analytics(db)
    return render_template('admin/reports.html', summary=data['summary'])

@admin_bp.route('/export-csv')
@login_required
@role_required('admin')
def export_csv():
    db = get_db()
    submissions = WasteModel.get_all(db)

    output = io.StringIO()
    writer = csv.writer(output)
    
    # CSV Header
    writer.writerow([
        'Waste ID', 'User ID', 'Category', 'Weight (kg)', 'Quantity', 
        'Condition', 'Location', 'Status', 'Matched Recycler', 'Processing Outcome', 'Submitted Date'
    ])

    for s in submissions:
        writer.writerow([
            s.get('waste_id'),
            s.get('user_id'),
            s.get('category'),
            s.get('weight'),
            s.get('quantity'),
            s.get('condition'),
            s.get('location'),
            s.get('status'),
            s.get('matched_recycler_name', 'N/A'),
            s.get('processing_type', 'Pending'),
            s.get('created_at').strftime('%Y-%m-%d %H:%M') if s.get('created_at') else ''
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=ecothreads_waste_report.csv"}
    )
