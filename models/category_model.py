from bson.objectid import ObjectId
from config import get_db

db = get_db()
collection = db['categorias']

class CategoryModel:
    @staticmethod
    def get_all():
        return list(collection.find())

    @staticmethod
    def get_by_id(category_id):
        return collection.find_one({'_id': ObjectId(category_id)})

    @staticmethod
    def get_by_type(category_type):
        return list(collection.find({'tipo': category_type}))

    @staticmethod
    def create(data):
        return collection.insert_one(data)

    @staticmethod
    def update(category_id, data):
        return collection.update_one({'_id': ObjectId(category_id)}, {'$set': data})

    @staticmethod
    def delete(category_id):
        return collection.delete_one({'_id': ObjectId(category_id)})
