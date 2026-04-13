from bson.objectid import ObjectId
from config import get_db
from utils.auth_utils import hash_password, verify_password

db = get_db()
collection = db['usuarios']

class UserModel:
    @staticmethod
    def get_all():
        return list(collection.find())

    @staticmethod
    def get_by_id(user_id):
        return collection.find_one({'_id': ObjectId(user_id)})

    @staticmethod
    def get_by_email(email):
        """Busca usuário por email."""
        return collection.find_one({'email': email})

    @staticmethod
    def create(data):
        """Cria novo usuário com senha criptografada."""
        if 'senha' in data:
            data['senha'] = hash_password(data['senha'])
        return collection.insert_one(data)

    @staticmethod
    def update(user_id, data):
        """Atualiza usuário. Se houver senha, criptografa."""
        if 'senha' in data:
            data['senha'] = hash_password(data['senha'])
        return collection.update_one({'_id': ObjectId(user_id)}, {'$set': data})

    @staticmethod
    def delete(user_id):
        return collection.delete_one({'_id': ObjectId(user_id)})

    @staticmethod
    def authenticate(email, password):
        """Autentica usuário verificando email e senha."""
        user = UserModel.get_by_email(email)
        if user and verify_password(user['senha'], password):
            return user
        return None
