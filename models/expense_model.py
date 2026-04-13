from bson.objectid import ObjectId
from config import get_db

db = get_db()
collection = db['despesas']

class ExpenseModel:
    @staticmethod
    def get_all():
        return list(collection.find())

    @staticmethod
    def get_by_user(user_id):
        """Retorna todas as despesas de um usuário específico."""
        return list(collection.find({'id_usuario': ObjectId(user_id)}))

    @staticmethod
    def get_by_id(expense_id):
        return collection.find_one({'_id': ObjectId(expense_id)})

    @staticmethod
    def create(data):
        return collection.insert_one(data)

    @staticmethod
    def update(expense_id, data):
        return collection.update_one({'_id': ObjectId(expense_id)}, {'$set': data})

    @staticmethod
    def delete(expense_id):
        return collection.delete_one({'_id': ObjectId(expense_id)})

    @staticmethod
    def get_by_user_and_id(user_id, expense_id):
        """Retorna despesa apenas se pertencer ao usuário."""
        return collection.find_one({
            '_id': ObjectId(expense_id),
            'id_usuario': ObjectId(user_id)
        })
