from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from bson import ObjectId

class UserModel:
    @staticmethod
    def create_user(db, name, email, password, role, user_type=None, phone=None, location=None):
        existing = db.users.find_one({'email': email.lower().strip()})
        if existing:
            return None, "Email already registered."
        
        user_doc = {
            'name': name.strip(),
            'email': email.lower().strip(),
            'password_hash': generate_password_hash(password),
            'role': role,  # 'user', 'recycler', 'admin'
            'user_type': user_type or 'Household',  # Household or Textile/Garment Company
            'phone': phone or '',
            'location': location or 'Tiruppur',
            'reward_points': 0,
            'total_points_earned': 0,
            'status': 'active',
            'created_at': datetime.now()
        }
        
        result = db.users.insert_one(user_doc)
        user_doc['_id'] = str(result.inserted_id)
        return user_doc, None

    @staticmethod
    def find_by_email(db, email):
        user = db.users.find_one({'email': email.lower().strip()})
        if user:
            user['_id'] = str(user['_id'])
        return user

    @staticmethod
    def find_by_id(db, user_id):
        try:
            user = db.users.find_one({'_id': ObjectId(user_id)})
            if user:
                user['_id'] = str(user['_id'])
            return user
        except Exception:
            return None

    @staticmethod
    def verify_password(user_doc, password):
        return check_password_hash(user_doc.get('password_hash', ''), password)

    @staticmethod
    def add_reward_points(db, user_id, points, reason="Waste activity"):
        try:
            db.users.update_one(
                {'_id': ObjectId(user_id)},
                {'$inc': {'reward_points': points, 'total_points_earned': points}}
            )
            # Log reward transaction
            db.rewards.insert_one({
                'user_id': str(user_id),
                'points': points,
                'activity': reason,
                'created_at': datetime.now()
            })
            return True
        except Exception as e:
            print("Error updating reward points:", e)
            return False

    @staticmethod
    def get_reward_history(db, user_id):
        rewards = list(db.rewards.find({'user_id': str(user_id)}).sort('created_at', -1))
        for r in rewards:
            r['_id'] = str(r['_id'])
        return rewards
