from bson.objectid import ObjectId
from config import get_db
from models.neo4j_base import Neo4jBase
import uuid
from flask import session
from datetime import datetime

class ExpenseModel:
    @staticmethod
    def _get_db_type():
        return session.get('db_type', 'mongodb')

    @staticmethod
    def get_all():
        if ExpenseModel._get_db_type() == 'neo4j':
            query = "MATCH (e:Expense) RETURN e"
            results = Neo4jBase.execute_query(query)
            items = []
            for record in results:
                e = dict(record['e'].items())
                e['_id'] = e.get('id')
                items.append(e)
            return items
            
        db = get_db()
        return list(db['despesas'].find())

    @staticmethod
    def get_by_user(user_id):
        if ExpenseModel._get_db_type() == 'neo4j':
            query = """
            MATCH (u:User {id: $user_id})<-[:OWNED_BY]-(e:Expense)
            OPTIONAL MATCH (e)-[:BELONGS_TO]->(c:Category)
            RETURN e, c.nome as categoria_nome, c.id as categoria_id
            """
            results = Neo4jBase.execute_query(query, {"user_id": user_id})
            items = []
            for record in results:
                e = dict(record['e'].items())
                e['_id'] = e.get('id')
                e['categoria_nome'] = record.get('categoria_nome')
                e['id_categoria'] = record.get('categoria_id')
                items.append(e)
            return items
            
        db = get_db()
        return list(db['despesas'].find({'id_usuario': ObjectId(user_id)}))

    @staticmethod
    def get_by_id(expense_id):
        if ExpenseModel._get_db_type() == 'neo4j':
            return Neo4jBase.get_by_id('Expense', expense_id)
            
        db = get_db()
        try:
            return db['despesas'].find_one({'_id': ObjectId(expense_id)})
        except:
            return None

    @staticmethod
    def create(data):
        if ExpenseModel._get_db_type() == 'neo4j':
            expense_id = str(uuid.uuid4())
            user_id = str(data.get('id_usuario'))
            cat_id = str(data.get('id_categoria'))
            
            # Formata data para string ISO se for datetime
            data_val = data.get('data', datetime.now())
            if hasattr(data_val, 'isoformat'):
                data_str = data_val.isoformat()
            else:
                data_str = str(data_val)

            query = """
            MATCH (u:User {id: $user_id})
            MATCH (c:Category {id: $cat_id})
            CREATE (e:Expense {
                id: $id,
                descricao: $desc,
                valor: $valor,
                data: $data
            })
            CREATE (e)-[:OWNED_BY]->(u)
            CREATE (e)-[:BELONGS_TO]->(c)
            RETURN e
            """
            Neo4jBase.execute_query(query, {
                "id": expense_id,
                "user_id": user_id,
                "cat_id": cat_id,
                "desc": data['descricao'],
                "valor": float(data['valor']),
                "data": data_str
            })
            return type('Obj', (), {'inserted_id': expense_id})
            
        db = get_db()
        return db['despesas'].insert_one(data)

    @staticmethod
    def update(expense_id, data):
        if ExpenseModel._get_db_type() == 'neo4j':
            # Se mudar categoria, precisa atualizar relacionamento
            cat_id = data.pop('id_categoria', None)
            
            props = ", ".join([f"e.{k} = ${k}" for k in data.keys()])
            query = f"MATCH (e:Expense {{id: $id}}) SET {props} "
            
            if cat_id:
                query += """
                WITH e
                MATCH (e)-[r:BELONGS_TO]->(:Category)
                DELETE r
                WITH e
                MATCH (c:Category {id: $cat_id})
                CREATE (e)-[:BELONGS_TO]->(c)
                """
                data['cat_id'] = str(cat_id)
                
            query += " RETURN e"
            params = {"id": expense_id, **data}
            Neo4jBase.execute_query(query, params)
            return True
            
        db = get_db()
        return db['despesas'].update_one({'_id': ObjectId(expense_id)}, {'$set': data})

    @staticmethod
    def delete(expense_id):
        if ExpenseModel._get_db_type() == 'neo4j':
            return Neo4jBase.delete('Expense', expense_id)
            
        db = get_db()
        return db['despesas'].delete_one({'_id': ObjectId(expense_id)})

    @staticmethod
    def get_by_user_and_id(user_id, expense_id):
        if ExpenseModel._get_db_type() == 'neo4j':
            query = """
            MATCH (u:User {id: $user_id})<-[:OWNED_BY]-(e:Expense {id: $id})
            OPTIONAL MATCH (e)-[:BELONGS_TO]->(c:Category)
            RETURN e, c.nome as categoria_nome, c.id as categoria_id
            """
            result = Neo4jBase.execute_query(query, {"user_id": user_id, "id": expense_id})
            if result:
                e = dict(result[0]['e'].items())
                e['_id'] = e.get('id')
                e['categoria_nome'] = result[0].get('categoria_nome')
                e['id_categoria'] = result[0].get('categoria_id')
                return e
            return None
            
        db = get_db()
        try:
            return db['despesas'].find_one({
                '_id': ObjectId(expense_id),
                'id_usuario': ObjectId(user_id)
            })
        except:
            return None
