import pymongo
from config import Config

uri = Config.MONGO_URI

try:
    print("Tentando conectar ao MongoDB Atlas...")
    client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
    info = client.server_info()
    print("Conexão bem-sucedida!")
    print(f"Versão do MongoDB: {info.get('version')}")
    
    db = client[Config.DB_NAME]
    collections = db.list_collection_names()
    print(f"Coleções no banco '{Config.DB_NAME}': {collections}")
    
except pymongo.errors.ServerSelectionTimeoutError as e:
    print("\nERRO: Tempo de conexão esgotado (Timeout).")
except pymongo.errors.OperationFailure as e:
    print(f"\nERRO de Operação: {e}")
except Exception as e:
    print(f"\nOcorreu um erro inesperado: {e}")
