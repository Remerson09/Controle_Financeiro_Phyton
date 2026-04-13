from pymongo import MongoClient
from bson.objectid import ObjectId
from config import Config

def test_connection():
    try:
        client = MongoClient(Config.MONGO_URI)
        db = client[Config.DB_NAME]
        
        print("--- TESTE 1: Inserindo Usuário ---")
        user_id = db.usuarios.insert_one({'nome': 'manoel'}).inserted_id
        print(f"Usuário 'manoel' inserido com ID: {user_id}")
        
        print("\n--- TESTE 2: Listando Usuários ---")
        for u in db.usuarios.find():
            print(f"ID: {u['_id']}, Nome: {u['nome']}")
            
        print("\n--- TESTE 3: Editando Usuário ---")
        db.usuarios.update_one({'_id': user_id}, {'$set': {'nome': 'MANOEL CAMPOS'}})
        updated_user = db.usuarios.find_one({'_id': user_id})
        print(f"Usuário atualizado: {updated_user['nome']}")
        
        print("\n--- TESTE 4: Criando Categoria ---")
        cat_id = db.categorias.insert_one({'nome': 'Salário'}).inserted_id
        print(f"Categoria 'Salário' inserida com ID: {cat_id}")
        
        print("\n--- TESTE 5: Lançando Receita ---")
        receita_id = db.receitas.insert_one({
            'descricao': 'Pagamento Mensal',
            'valor': 5000.00,
            'usuario_id': str(user_id),
            'categoria_id': str(cat_id)
        }).inserted_id
        print(f"Receita vinculada ao usuário {updated_user['nome']} inserida.")
        
        print("\nConexão e operações básicas concluídas com sucesso!")
        
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    test_connection()
