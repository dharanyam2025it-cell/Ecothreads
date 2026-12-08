from datetime import datetime
from bson import ObjectId
from werkzeug.security import generate_password_hash

class RecyclerModel:
    @staticmethod
    def create_recycler(db, org_name, email, password, phone, org_type, accepted_materials, max_capacity, location):
        existing = db.users.find_one({'email': email.lower().strip()})
        if existing:
            return None, "Email already registered."

        user_doc = {
            'name': org_name.strip(),
            'email': email.lower().strip(),
            'password_hash': generate_password_hash(password),
            'role': 'recycler',
            'org_type': org_type, # 'Recycler', 'NGO', 'Upcycling Unit'
            'accepted_materials': accepted_materials if isinstance(accepted_materials, list) else [accepted_materials],
            'max_capacity': float(max_capacity) if max_capacity else 1000.0,
            'current_capacity_used': 0.0,
            'location': location or 'Tiruppur',
            'phone': phone or '',
            'status': 'pending', # Admin approval required! 'pending', 'approved', 'active', 'deactivated'
            'created_at': datetime.now()
        }
        
        result = db.users.insert_one(user_doc)
        user_doc['_id'] = str(result.inserted_id)

        # Also register in recyclers collection for specialized queries
        recycler_profile = {
            'user_id': str(result.inserted_id),
            'org_name': org_name,
            'org_type': org_type,
            'email': email.lower().strip(),
            'accepted_materials': user_doc['accepted_materials'],
            'max_capacity': user_doc['max_capacity'],
            'location': location,
            'status': 'pending',
            'created_at': datetime.now()
        }
        db.recyclers.insert_one(recycler_profile)

        return user_doc, None

    @staticmethod
    def get_all_approved(db):
        recyclers = list(db.users.find({'role': 'recycler', 'status': {'$in': ['approved', 'active']}}))
        for r in recyclers:
            r['_id'] = str(r['_id'])
        return recyclers

    @staticmethod
    def get_all(db):
        recyclers = list(db.users.find({'role': 'recycler'}).sort('created_at', -1))
        for r in recyclers:
            r['_id'] = str(r['_id'])
        return recyclers

    @staticmethod
    def update_approval_status(db, user_id, status):
        try:
            db.users.update_one({'_id': ObjectId(user_id)}, {'$set': {'status': status}})
            db.recyclers.update_one({'user_id': str(user_id)}, {'$set': {'status': status}})
            return True
        except Exception as e:
            print("Error updating recycler status:", e)
            return False
