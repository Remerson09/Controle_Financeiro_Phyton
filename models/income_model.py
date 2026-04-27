from bson.objectid import ObjectId
from config import get_db
from models.neo4j_base import Neo4jBase
import uuid
from flask import session
from datetime import datetime

class IncomeModel:
    @staticmethod
    def _get_db_type():
        return session.get('db_type', 'mongodb')

    @staticmethod
    def get_all():
        if IncomeModel._get_db_type() == 'neo4j':
            query = "MATCH (i:Income) RETURN i"
            results = Neo4jBase.execute_query(query)
            items = []
            for record in results:
                i = dict(record['i'].items())
                i['_id'] = i.get('id')
                items.append(i)
            return items
            
        db = get_db()
        return list(db['receitas'].find())

    @staticmethod
    def get_by_user(user_id):
        if IncomeModel._get_db_type() == 'neo4j':
            query = """
            MATCH (u:User {id: $user_id})<-[:OWNED_BY]-(i:Income)
            OPTIONAL MATCH (i)-[:BELONGS_TO]->(c:Category)
            RETURN i, c.nome as categoria_nome, c.id as categoria_id
            """
            results = Neo4jBase.execute_query(query, {"user_id": user_id})
            items = []
            for record in results:
                i = dict(record['i'].items())
                i['_id'] = i.get('id')
                i['categoria_nome'] = record.get('categoria_nome')
                i['id_categoria'] = record.get('categoria_id')
                items.append(i)
            return items
            
        db = get_db()
        return list(db['receitas'].find({'id_usuario': ObjectId(user_id)}))

    @staticmethod
    def get_by_id(income_id):
        if IncomeModel._get_db_type() == 'neo4j':
            return Neo4jBase.get_by_id('Income', income_id)
            
        db = get_db()
        try:
            return db['receitas'].find_one({'_id': ObjectId(income_id)})
        except:
            return None

    @staticmethod
    def create(data):
        if IncomeModel._get_db_type() == 'neo4j':
            income_id = str(uuid.uuid4())
            user_id = str(data.get('id_usuario'))
            cat_id = str(data.get('id_categoria'))
            
            data_val = data.get('data', datetime.now())
            if hasattr(data_val, 'isoformat'):
                data_str = data_val.isoformat()
            else:
                data_str = str(data_val)

            query = """
            MATCH (u:User {id: $user_id})
            MATCH (c:Category {id: $cat_id})
            CREATE (i:Income {
                id: $id,
                descricao: $desc,
                valor: $valor,
                data: $data
            })
            CREATE (i)-[:OWNED_BY]->(u)
            CREATE (i)-[:BELONGS_TO]->(c)
            RETURN i
            """
            Neo4jBase.execute_query(query, {
                "id": income_id,
                "user_id": user_id,
                "cat_id": cat_id,
                "desc": data['descricao'],
                "valor": float(data['valor']),
                "data": data_str
            })
            return type('Obj', (), {'inserted_id': income_id})
            
        db = get_db()
        return db['receitas'].insert_one(data)

    @staticmethod
    def update(income_id, data):
        if IncomeModel._get_db_type() == 'neo4j':
            cat_id = data.pop('id_categoria', None)
            
            props = ", ".join([f"i.{k} = ${k}" for k in data.keys()])
            query = f"MATCH (i:Income {{id: $id}}) SET {props} "
            
            if cat_id:
                query += """
                WITH i
                MATCH (i)-[r:BELONGS_TO]->(:Category)
                DELETE r
                WITH i
                MATCH (c:Category {id: $cat_id})
                CREATE (i)-[:BELONGS_TO]->(c)
                """
                data['cat_id'] = str(cat_id)
                
            query += " RETURN i"
            params = {"id": income_id, **data}
            Neo4jBase.execute_query(query, params)
            return True
            
        db = get_db()
        return db['receitas'].update_one({'_id': ObjectId(income_id)}, {'$set': data})

    @staticmethod
    def delete(income_id):
        if IncomeModel._get_db_type() == 'neo4j':
            return Neo4jBase.delete('Income', income_id)
            
        db = get_db()
        return db['receitas'].delete_one({'_id': ObjectId(income_id)})

    @staticmethod
    def get_by_user_and_id(user_id, income_id):
        if IncomeModel._get_db_type() == 'neo4j':
            query = """
            MATCH (u:User {id: $user_id})<-[:OWNED_BY]-(i:Income {id: $id})
            OPTIONAL MATCH (i)-[:BELONGS_TO]->(c:Category)
            RETURN i, c.nome as categoria_nome, c.id as categoria_id
            """
            result = Neo4jBase.execute_query(query, {"user_id": user_id, "id": income_id})
            if result:
                i = dict(result[0]['i'].items())
                i['_id'] = i.get('id')
                i['categoria_nome'] = result[0].get('categoria_nome')
                i['id_categoria'] = result[0].get('categoria_id')
                return i
            return None
            
        db = get_db()
        try:
            return db['receitas'].find_one({
                '_id': ObjectId(income_id),
                'id_usuario': ObjectId(user_id)
            })
        except:
            return None
