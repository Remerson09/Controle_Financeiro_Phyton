from neo4j import GraphDatabase
from config import Config
import uuid

class Neo4jBase:
    _driver = None

    @classmethod
    def get_driver(cls):
        if cls._driver is None:
            cls._driver = GraphDatabase.driver(
                Config.NEO4J_URI,
                auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD)
            )
        return cls._driver

    @classmethod
    def execute_query(cls, query, parameters=None):
        with cls.get_driver().session() as session:
            result = session.run(query, parameters or {})
            return list(result)

    @classmethod
    def close(cls):
        if cls._driver:
            cls._driver.close()
            cls._driver = None

    @classmethod
    def get_by_id(cls, label, node_id):
        query = f"MATCH (n:{label} {{id: $id}}) RETURN n"
        result = cls.execute_query(query, {"id": node_id})
        if result:
            node = result[0]['n']
            data = dict(node.items())
            data['_id'] = data.get('id') # Compatibilidade com o resto do código que usa _id
            return data
        return None

    @classmethod
    def delete(cls, label, node_id):
        query = f"MATCH (n:{label} {{id: $id}}) DETACH DELETE n"
        cls.execute_query(query, {"id": node_id})
        return True
