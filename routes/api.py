from flask import Blueprint, jsonify, session
from models.db import get_db
from models.waste import WasteModel
from models.recycler import RecyclerModel
from models.notification import NotificationModel
from ai.analytics import AIWasteAnalytics
from ai.recycler_matching import AIRecyclerMatcher

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/map-locations')
def map_locations():
    db = get_db()
    
    # Fetch active waste submissions
    submissions = WasteModel.get_all(db)
    # Fetch active recyclers
    recyclers = RecyclerModel.get_all_approved(db)

    locations_data = {
        'wastes': [],
        'recyclers': []
    }

    for s in submissions:
        loc_name = s.get('location', 'Tiruppur')
        coords = AIRecyclerMatcher.LOCATION_COORDS.get(loc_name, (11.1085, 77.3411))
        locations_data['wastes'].append({
            'id': s.get('waste_id'),
            'category': s.get('category'),
            'weight': s.get('weight'),
            'location': loc_name,
            'status': s.get('status'),
            'lat': coords[0] + (hash(s.get('waste_id', '')) % 100) * 0.0001,  # slight offset for visual jitter
            'lng': coords[1] + (hash(s.get('category', '')) % 100) * 0.0001
        })

    for r in recyclers:
        loc_name = r.get('location', 'Tiruppur')
        coords = AIRecyclerMatcher.LOCATION_COORDS.get(loc_name, (11.1085, 77.3411))
        locations_data['recyclers'].append({
            'name': r.get('name'),
            'org_type': r.get('org_type', 'Recycler'),
            'accepted': ", ".join(r.get('accepted_materials', [])),
            'location': loc_name,
            'lat': coords[0] - 0.005,
            'lng': coords[1] + 0.005
        })

    return jsonify(locations_data)

@api_bp.route('/chart-analytics')
def chart_analytics():
    db = get_db()
    analytics_data = AIWasteAnalytics.generate_full_analytics(db)
    return jsonify(analytics_data)

@api_bp.route('/notification-read/<notif_id>', methods=['POST'])
def mark_notif_read(notif_id):
    db = get_db()
    success = NotificationModel.mark_as_read(db, notif_id)
    return jsonify({'success': success})
