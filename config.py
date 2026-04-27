import os
from pymongo import MongoClient

class Config:
    # MongoDB
    MONGO_URI = "mongodb+srv://remersonchagas_db_user:root@clustero.jrfmpmw.mongodb.net/?appName=Clustero"
    DB_NAME = 'personal_finance'
    
    # Neo4j
    NEO4J_URI = "neo4j+s://cdcfabd4.databases.neo4j.io"
    NEO4J_USER = "neo4j"
    NEO4J_PASSWORD = "gC1utLcohaKf8TLsb-SrF-ZmywnVuN5xaYi3fLd6OYo"
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'sua-chave-secreta-super-segura-aqui-mude-em-producao'
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hora em segundos

def get_db():
    client = MongoClient(Config.MONGO_URI)
    return client[Config.DB_NAME]
