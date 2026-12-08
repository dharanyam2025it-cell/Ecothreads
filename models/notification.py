from datetime import datetime
from bson import ObjectId

class NotificationModel:
    @staticmethod
    def create_notification(db, recipient_id_or_role, title, message, notif_type="info", link=""):
        doc = {
            'recipient': str(recipient_id_or_role),  # Can be a user_id or role ('user', 'recycler', 'admin')
            'title': title,
            'message': message,
            'type': notif_type,
            'link': link,
            'is_read': False,
            'created_at': datetime.now()
        }
        result = db.notifications.insert_one(doc)
        doc['_id'] = str(result.inserted_id)
        return doc

    @staticmethod
    def get_for_recipient(db, recipient_id, role=None):
        query = {'$or': [{'recipient': str(recipient_id)}]}
        if role:
            query['$or'].append({'recipient': role})
            
        notifications = list(db.notifications.find(query).sort('created_at', -1).limit(20))
        for n in notifications:
            n['_id'] = str(n['_id'])
        return notifications

    @staticmethod
    def mark_as_read(db, notif_id):
        try:
            db.notifications.update_one({'_id': ObjectId(notif_id)}, {'$set': {'is_read': True}})
            return True
        except Exception:
            return False
