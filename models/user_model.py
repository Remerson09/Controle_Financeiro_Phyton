from bson.objectid import ObjectId
from config import get_db
from utils.auth_utils import hash_password, verify_password
from models.neo4j_base import Neo4jBase
import uuid
from flask import session

class UserModel:
    @staticmethod
    def _get_db_type():
        return session.get('db_type', 'mongodb')

    @staticmethod
    def get_all():
        if UserModel._get_db_type() == 'neo4j':
            query = "MATCH (u:User) RETURN u"
            results = Neo4jBase.execute_query(query)
            users = []
            for record in results:
                u = dict(record['u'].items())
                u['_id'] = u.get('id')
                users.append(u)
            return users
        
        db = get_db()
        return list(db['usuarios'].find())

    @staticmethod
    def get_by_id(user_id):
        if UserModel._get_db_type() == 'neo4j':
            return Neo4jBase.get_by_id('User', user_id)
        
        db = get_db()
        try:
            return db['usuarios'].find_one({'_id': ObjectId(user_id)})
        except:
            return None

    @staticmethod
    def get_by_email(email):
        if UserModel._get_db_type() == 'neo4j':
            query = "MATCH (u:User {email: $email}) RETURN u"
            result = Neo4jBase.execute_query(query, {"email": email})
            if result:
                u = dict(result[0]['u'].items())
                u['_id'] = u.get('id')
                return u
            return None
            
        db = get_db()
        return db['usuarios'].find_one({'email': email})

    @staticmethod
    def create(data):
        if 'senha' in data:
            data['senha'] = hash_password(data['senha'])
            
        if UserModel._get_db_type() == 'neo4j':
            user_id = str(uuid.uuid4())
            query = """
            CREATE (u:User {
                id: $id,
                nome: $nome,
                email: $email,
                senha: $senha
            }) RETURN u
            """
            Neo4jBase.execute_query(query, {
                "id": user_id,
                "nome": data['nome'],
                "email": data['email'],
                "senha": data['senha']
            })
            return type('Obj', (), {'inserted_id': user_id})

        db = get_db()
        return db['usuarios'].insert_one(data)

    @staticmethod
    def update(user_id, data):
        if 'senha' in data:
            data['senha'] = hash_password(data['senha'])
            
        if UserModel._get_db_type() == 'neo4j':
            props = ", ".join([f"u.{k} = ${k}" for k in data.keys()])
            query = f"MATCH (u:User {{id: $id}}) SET {props} RETURN u"
            params = {"id": user_id, **data}
            Neo4jBase.execute_query(query, params)
            return True

        db = get_db()
        return db['usuarios'].update_one({'_id': ObjectId(user_id)}, {'$set': data})

    @staticmethod
    def delete(user_id):
        if UserModel._get_db_type() == 'neo4j':
            return Neo4jBase.delete('User', user_id)
            
        db = get_db()
        return db['usuarios'].delete_one({'_id': ObjectId(user_id)})

    @staticmethod
    def authenticate(email, password):
        user = UserModel.get_by_email(email)
        if user and verify_password(user['senha'], password):
            return user
        return None
