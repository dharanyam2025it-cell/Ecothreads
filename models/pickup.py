from datetime import datetime
from bson import ObjectId

class PickupModel:
    @staticmethod
    def create_request(db, waste_id, user_id, recycler_id, recycler_name):
        doc = {
            'waste_id': waste_id,
            'user_id': str(user_id),
            'recycler_id': str(recycler_id),
            'recycler_name': recycler_name,
            'status': 'Requested', # Requested, Accepted, Pickup Scheduled, Collected, Completed, Rejected
            'scheduled_date': None,
            'notes': '',
            'processing_type': None, # Reuse, Repair, Recycle
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        result = db.pickup_requests.insert_one(doc)
        doc['_id'] = str(result.inserted_id)
        return doc

    @staticmethod
    def get_by_waste_id(db, waste_id):
        pickup = db.pickup_requests.find_one({'waste_id': waste_id})
        if pickup:
            pickup['_id'] = str(pickup['_id'])
        return pickup

    @staticmethod
    def get_by_recycler(db, recycler_id):
        pickups = list(db.pickup_requests.find({'recycler_id': str(recycler_id)}).sort('created_at', -1))
        for p in pickups:
            p['_id'] = str(p['_id'])
        return pickups

    @staticmethod
    def get_all(db):
        pickups = list(db.pickup_requests.find({}).sort('created_at', -1))
        for p in pickups:
            p['_id'] = str(p['_id'])
        return pickups

    @staticmethod
    def update_pickup_schedule(db, waste_id, scheduled_date, notes=""):
        try:
            db.pickup_requests.update_one(
                {'waste_id': waste_id},
                {
                    '$set': {
                        'status': 'Pickup Scheduled',
                        'scheduled_date': scheduled_date,
                        'notes': notes,
                        'updated_at': datetime.now()
                    }
                }
            )
            return True
        except Exception as e:
            print("Error updating pickup schedule:", e)
            return False

    @staticmethod
    def mark_collected_and_processed(db, waste_id, processing_type):
        try:
            db.pickup_requests.update_one(
                {'waste_id': waste_id},
                {
                    '$set': {
                        'status': 'Completed',
                        'processing_type': processing_type,
                        'updated_at': datetime.now()
                    }
                }
            )
            return True
        except Exception as e:
            print("Error completing pickup request:", e)
            return False
