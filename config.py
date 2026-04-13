from pymongo import MongoClient
import os

class Config:
    MONGO_URI = "mongodb+srv://remersonchagas_db_user:root@clustero.jrfmpmw.mongodb.net/?appName=Clustero"
    DB_NAME = 'personal_finance'
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'sua-chave-secreta-super-segura-aqui-mude-em-producao'
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hora em segundos

def get_db():
    client = MongoClient(Config.MONGO_URI)
    return client[Config.DB_NAME]
