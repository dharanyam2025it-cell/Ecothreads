from datetime import datetime
import random
from bson import ObjectId

class WasteModel:
    @staticmethod
    def generate_waste_id(db):
        year = datetime.now().year
        count = db.waste_submissions.count_documents({}) + 101
        rand_suffix = random.randint(10, 99)
        return f"ETW-{year}-{count}{rand_suffix}"

    @staticmethod
    def create_submission(db, user_id, category, weight, quantity, condition, location, description="", image_url=""):
        waste_id = WasteModel.generate_waste_id(db)
        
        doc = {
            'waste_id': waste_id,
            'user_id': str(user_id),
            'category': category,
            'weight': float(weight),
            'quantity': int(quantity) if quantity else 1,
            'condition': condition,
            'location': location,
            'description': description,
            'image_url': image_url or '/static/images/default_textile.jpg',
            'status': 'Submitted',  # 'Submitted', 'Recycler Matched', 'Pickup Accepted', 'Pickup Scheduled', 'Collected', 'Processed'
            'matched_recycler_id': None,
            'matched_recycler_name': None,
            'ai_recommendations': [], # Top match scores and explanations
            'processing_type': None,  # 'Reuse', 'Repair', 'Recycle'
            'created_at': datetime.now(),
            'collected_at': None,
            'processed_at': None
        }
        
        result = db.waste_submissions.insert_one(doc)
        doc['_id'] = str(result.inserted_id)
        return doc

    @staticmethod
    def get_by_id(db, waste_obj_id_or_waste_id):
        try:
            waste = db.waste_submissions.find_one({'_id': ObjectId(waste_obj_id_or_waste_id)})
        except Exception:
            waste = db.waste_submissions.find_one({'waste_id': waste_obj_id_or_waste_id})
            
        if waste:
            waste['_id'] = str(waste['_id'])
        return waste

    @staticmethod
    def get_by_user(db, user_id):
        submissions = list(db.waste_submissions.find({'user_id': str(user_id)}).sort('created_at', -1))
        for item in submissions:
            item['_id'] = str(item['_id'])
        return submissions

    @staticmethod
    def get_all(db, filters=None):
        query = {}
        if filters:
            if filters.get('category'):
                query['category'] = filters['category']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('location'):
                query['location'] = {'$regex': filters['location'], '$options': 'i'}
                
        submissions = list(db.waste_submissions.find(query).sort('created_at', -1))
        for item in submissions:
            item['_id'] = str(item['_id'])
        return submissions

    @staticmethod
    def update_status(db, waste_id, status, matched_recycler_id=None, matched_recycler_name=None, processing_type=None):
        update_data = {'status': status}
        if matched_recycler_id:
            update_data['matched_recycler_id'] = str(matched_recycler_id)
        if matched_recycler_name:
            update_data['matched_recycler_name'] = matched_recycler_name
        if status == 'Collected':
            update_data['collected_at'] = datetime.now()
        if processing_type:
            update_data['processing_type'] = processing_type
            update_data['processed_at'] = datetime.now()

        try:
            db.waste_submissions.update_one(
                {'waste_id': waste_id},
                {'$set': update_data}
            )
            return True
        except Exception as e:
            print("Error updating waste status:", e)
            return False
