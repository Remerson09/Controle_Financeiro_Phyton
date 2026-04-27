from bson.objectid import ObjectId
from config import get_db
from models.neo4j_base import Neo4jBase
import uuid
from flask import session

class CategoryModel:
    @staticmethod
    def _get_db_type():
        return session.get('db_type', 'mongodb')

    @staticmethod
    def get_all():
        if CategoryModel._get_db_type() == 'neo4j':
            query = "MATCH (c:Category) RETURN c"
            results = Neo4jBase.execute_query(query)
            categories = []
            for record in results:
                c = dict(record['c'].items())
                c['_id'] = c.get('id')
                categories.append(c)
            return categories
            
        db = get_db()
        return list(db['categorias'].find())

    @staticmethod
    def get_by_id(category_id):
        if CategoryModel._get_db_type() == 'neo4j':
            return Neo4jBase.get_by_id('Category', category_id)
            
        db = get_db()
        try:
            return db['categorias'].find_one({'_id': ObjectId(category_id)})
        except:
            return None

    @staticmethod
    def get_by_type(category_type):
        if CategoryModel._get_db_type() == 'neo4j':
            query = "MATCH (c:Category {tipo: $tipo}) RETURN c"
            results = Neo4jBase.execute_query(query, {"tipo": category_type})
            categories = []
            for record in results:
                c = dict(record['c'].items())
                c['_id'] = c.get('id')
                categories.append(c)
            return categories
            
        db = get_db()
        return list(db['categorias'].find({'tipo': category_type}))

    @staticmethod
    def create(data):
        if CategoryModel._get_db_type() == 'neo4j':
            cat_id = str(uuid.uuid4())
            query = "CREATE (c:Category {id: $id, nome: $nome, tipo: $tipo}) RETURN c"
            Neo4jBase.execute_query(query, {
                "id": cat_id,
                "nome": data['nome'],
                "tipo": data['tipo']
            })
            return type('Obj', (), {'inserted_id': cat_id})
            
        db = get_db()
        return db['categorias'].insert_one(data)

    @staticmethod
    def update(category_id, data):
        if CategoryModel._get_db_type() == 'neo4j':
            props = ", ".join([f"c.{k} = ${k}" for k in data.keys()])
            query = f"MATCH (c:Category {{id: $id}}) SET {props} RETURN c"
            params = {"id": category_id, **data}
            Neo4jBase.execute_query(query, params)
            return True
            
        db = get_db()
        return db['categorias'].update_one({'_id': ObjectId(category_id)}, {'$set': data})

    @staticmethod
    def delete(category_id):
        if CategoryModel._get_db_type() == 'neo4j':
            return Neo4jBase.delete('Category', category_id)
            
        db = get_db()
        return db['categorias'].delete_one({'_id': ObjectId(category_id)})
