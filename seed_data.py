import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from models.db import get_mongo_client
from models.waste import WasteModel
from ai.recycler_matching import AIRecyclerMatcher

def seed_database():
    print("[+] Connecting to MongoDB to seed EcoThreads demo data...")
    db = get_mongo_client()

    # Clear existing collections to ensure fresh clean demo data
    db.users.drop()
    db.waste_submissions.drop()
    db.recyclers.drop()
    db.pickup_requests.drop()
    db.notifications.drop()
    db.rewards.drop()

    print("1. Seeding Users...")
    # Admin User
    admin_doc = {
        'name': 'EcoThreads Admin',
        'email': 'admin@ecothreads.org',
        'password_hash': generate_password_hash('admin123'),
        'role': 'admin',
        'user_type': 'System Admin',
        'phone': '+91 9998887770',
        'location': 'Tiruppur',
        'reward_points': 0,
        'total_points_earned': 0,
        'status': 'active',
        'created_at': datetime.now() - timedelta(days=60)
    }
    admin_id = str(db.users.insert_one(admin_doc).inserted_id)

    # Household User (Dharanya M)
    user_dharanya = {
        'name': 'Dharanya M',
        'email': 'dharanya@example.com',
        'password_hash': generate_password_hash('user123'),
        'role': 'user',
        'user_type': 'Household',
        'phone': '+91 9876543210',
        'location': 'Tiruppur',
        'reward_points': 120,
        'total_points_earned': 120,
        'status': 'active',
        'created_at': datetime.now() - timedelta(days=30)
    }
    u1_id = str(db.users.insert_one(user_dharanya).inserted_id)

    # Garment Company User (Apex Garments Pvt Ltd)
    user_company = {
        'name': 'Apex Garments Pvt Ltd',
        'email': 'contact@apexgarments.com',
        'password_hash': generate_password_hash('company123'),
        'role': 'user',
        'user_type': 'Textile/Garment Company',
        'phone': '+91 9876543211',
        'location': 'Coimbatore',
        'reward_points': 240,
        'total_points_earned': 240,
        'status': 'active',
        'created_at': datetime.now() - timedelta(days=45)
    }
    u2_id = str(db.users.insert_one(user_company).inserted_id)

    print("2. Seeding Recyclers & NGOs...")
    # Recycler 1: ABC Denim Recycling Unit
    rec_denim = {
        'name': 'ABC Denim Recycling Unit',
        'email': 'info@abcdenimrecycling.com',
        'password_hash': generate_password_hash('recycler123'),
        'role': 'recycler',
        'org_type': 'Recycler',
        'accepted_materials': ['Denim Waste', 'Cotton Waste', 'Mixed Textile Waste'],
        'max_capacity': 2500.0,
        'current_capacity_used': 350.0,
        'location': 'Tiruppur',
        'phone': '+91 9876500101',
        'status': 'approved',
        'created_at': datetime.now() - timedelta(days=50)
    }
    r1_id = str(db.users.insert_one(rec_denim).inserted_id)

    # Recycler 2: Cotton Fiber Spinning Mill
    rec_cotton = {
        'name': 'Cotton Fiber Spinning Mill',
        'email': 'support@cottonfibermill.org',
        'password_hash': generate_password_hash('recycler123'),
        'role': 'recycler',
        'org_type': 'Recycler',
        'accepted_materials': ['Cotton Waste', 'Fabric Scraps', 'Old Clothes'],
        'max_capacity': 4000.0,
        'current_capacity_used': 600.0,
        'location': 'Coimbatore',
        'phone': '+91 9876500102',
        'status': 'approved',
        'created_at': datetime.now() - timedelta(days=40)
    }
    r2_id = str(db.users.insert_one(rec_cotton).inserted_id)

    # Recycler 3: EcoUpcycle Craft Studio
    rec_upcycle = {
        'name': 'EcoUpcycle Craft Studio',
        'email': 'hello@ecoupcycle.in',
        'password_hash': generate_password_hash('recycler123'),
        'role': 'recycler',
        'org_type': 'Upcycling Unit',
        'accepted_materials': ['Fabric Scraps', 'Old Clothes', 'Denim Waste'],
        'max_capacity': 800.0,
        'current_capacity_used': 120.0,
        'location': 'Erode',
        'phone': '+91 9876500103',
        'status': 'approved',
        'created_at': datetime.now() - timedelta(days=35)
    }
    r3_id = str(db.users.insert_one(rec_upcycle).inserted_id)

    # Recycler 4: Clothing Aid NGO
    rec_ngo = {
        'name': 'Clothing Aid NGO',
        'email': 'help@clothingaid.org',
        'password_hash': generate_password_hash('ngo123'),
        'role': 'recycler',
        'org_type': 'NGO',
        'accepted_materials': ['Old Clothes', 'Cotton Waste'],
        'max_capacity': 1500.0,
        'current_capacity_used': 200.0,
        'location': 'Chennai',
        'phone': '+91 9876500104',
        'status': 'approved',
        'created_at': datetime.now() - timedelta(days=30)
    }
    r4_id = str(db.users.insert_one(rec_ngo).inserted_id)

    # Also insert profiles into recyclers collection
    for r_user in [rec_denim, rec_cotton, rec_upcycle, rec_ngo]:
        db.recyclers.insert_one({
            'user_id': str(r_user['_id']),
            'org_name': r_user['name'],
            'org_type': r_user['org_type'],
            'email': r_user['email'],
            'accepted_materials': r_user['accepted_materials'],
            'max_capacity': r_user['max_capacity'],
            'location': r_user['location'],
            'status': 'approved',
            'created_at': r_user['created_at']
        })

    print("3. Seeding Waste Submissions & AI Matches...")
    # Waste 1: Cotton Waste (5 kg) - Collected
    w1_doc = {
        'waste_id': 'ETW-2026-00125',
        'user_id': u1_id,
        'category': 'Cotton Waste',
        'weight': 5.0,
        'quantity': 1,
        'condition': 'Good',
        'location': 'Tiruppur',
        'description': 'Clean post-industrial cotton cutting scraps',
        'image_url': '/static/images/default_textile.jpg',
        'status': 'Collected',
        'matched_recycler_id': r2_id,
        'matched_recycler_name': 'Cotton Fiber Spinning Mill',
        'ai_recommendations': [],
        'processing_type': 'Reuse',
        'created_at': datetime.now() - timedelta(days=12),
        'collected_at': datetime.now() - timedelta(days=10),
        'processed_at': datetime.now() - timedelta(days=10)
    }
    w1_doc['ai_recommendations'] = AIRecyclerMatcher.get_matches_for_waste(db, w1_doc)
    db.waste_submissions.insert_one(w1_doc)

    # Waste 2: Denim Waste (3 kg) - Pickup Scheduled
    w2_doc = {
        'waste_id': 'ETW-2026-00126',
        'user_id': u1_id,
        'category': 'Denim Waste',
        'weight': 3.0,
        'quantity': 2,
        'condition': 'Good',
        'location': 'Tiruppur',
        'description': 'Old denim jeans and offcut panels',
        'image_url': '/static/images/default_textile.jpg',
        'status': 'Pickup Scheduled',
        'matched_recycler_id': r1_id,
        'matched_recycler_name': 'ABC Denim Recycling Unit',
        'ai_recommendations': [],
        'processing_type': 'Recycle',
        'created_at': datetime.now() - timedelta(days=5),
        'collected_at': None,
        'processed_at': None
    }
    w2_doc['ai_recommendations'] = AIRecyclerMatcher.get_matches_for_waste(db, w2_doc)
    db.waste_submissions.insert_one(w2_doc)

    # Waste 3: Fabric Scraps (4 kg) - Pending / Matched
    w3_doc = {
        'waste_id': 'ETW-2026-00127',
        'user_id': u1_id,
        'category': 'Fabric Scraps',
        'weight': 4.0,
        'quantity': 1,
        'condition': 'Damaged',
        'location': 'Tiruppur',
        'description': 'Mixed pattern cutting table scraps',
        'image_url': '/static/images/default_textile.jpg',
        'status': 'Recycler Matched',
        'matched_recycler_id': r3_id,
        'matched_recycler_name': 'EcoUpcycle Craft Studio',
        'ai_recommendations': [],
        'processing_type': None,
        'created_at': datetime.now() - timedelta(days=2),
        'collected_at': None,
        'processed_at': None
    }
    w3_doc['ai_recommendations'] = AIRecyclerMatcher.get_matches_for_waste(db, w3_doc)
    db.waste_submissions.insert_one(w3_doc)

    # Waste 4: Mixed Textile (12.5 kg from Garment Company) - Collected & Processed
    w4_doc = {
        'waste_id': 'ETW-2026-00128',
        'user_id': u2_id,
        'category': 'Mixed Textile Waste',
        'weight': 12.5,
        'quantity': 5,
        'condition': 'Mixed',
        'location': 'Coimbatore',
        'description': 'Garment factory end-of-roll inventory leftovers',
        'image_url': '/static/images/default_textile.jpg',
        'status': 'Processed',
        'matched_recycler_id': r2_id,
        'matched_recycler_name': 'Cotton Fiber Spinning Mill',
        'ai_recommendations': [],
        'processing_type': 'Recycle',
        'created_at': datetime.now() - timedelta(days=15),
        'collected_at': datetime.now() - timedelta(days=14),
        'processed_at': datetime.now() - timedelta(days=14)
    }
    w4_doc['ai_recommendations'] = AIRecyclerMatcher.get_matches_for_waste(db, w4_doc)
    db.waste_submissions.insert_one(w4_doc)

    print("4. Seeding Pickups, Rewards & Notifications...")
    # Pickup requests
    db.pickup_requests.insert_one({
        'waste_id': 'ETW-2026-00125',
        'user_id': u1_id,
        'recycler_id': r2_id,
        'recycler_name': 'Cotton Fiber Spinning Mill',
        'status': 'Completed',
        'scheduled_date': (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d'),
        'notes': 'Doorstep pickup completed',
        'processing_type': 'Reuse',
        'created_at': datetime.now() - timedelta(days=12),
        'updated_at': datetime.now() - timedelta(days=10)
    })

    db.pickup_requests.insert_one({
        'waste_id': 'ETW-2026-00126',
        'user_id': u1_id,
        'recycler_id': r1_id,
        'recycler_name': 'ABC Denim Recycling Unit',
        'status': 'Pickup Scheduled',
        'scheduled_date': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
        'notes': 'Driver: Sundar (+91 9876000123)',
        'processing_type': None,
        'created_at': datetime.now() - timedelta(days=5),
        'updated_at': datetime.now() - timedelta(days=3)
    })

    # Rewards logs
    db.rewards.insert_one({'user_id': u1_id, 'points': 10, 'activity': 'Submitted batch ETW-2026-00125', 'created_at': datetime.now() - timedelta(days=12)})
    db.rewards.insert_one({'user_id': u1_id, 'points': 20, 'activity': 'Collected & Processed ETW-2026-00125 (Reuse)', 'created_at': datetime.now() - timedelta(days=10)})
    db.rewards.insert_one({'user_id': u1_id, 'points': 10, 'activity': 'Submitted batch ETW-2026-00126', 'created_at': datetime.now() - timedelta(days=5)})

    # System notifications
    db.notifications.insert_one({'recipient': u1_id, 'title': 'Pickup Scheduled!', 'message': 'ABC Denim Recycling Unit scheduled pickup for ETW-2026-00126.', 'type': 'success', 'is_read': False, 'created_at': datetime.now() - timedelta(days=3)})
    db.notifications.insert_one({'recipient': u1_id, 'title': 'Reward Points Added', 'message': 'You earned +20 points for waste collection ETW-2026-00125.', 'type': 'success', 'is_read': True, 'created_at': datetime.now() - timedelta(days=10)})

    print("[SUCCESS] MongoDB successfully populated with EcoThreads demo data!")

if __name__ == '__main__':
    seed_database()

if __name__ == '__main__':
    seed_database()
