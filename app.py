from flask import Flask
from flask_session import Session
from config import Config
from controllers.main_controller import main_bp
from controllers.auth_controller import auth_bp
from controllers.user_controller import user_bp
from controllers.category_controller import category_bp
from controllers.income_controller import income_bp
from controllers.expense_controller import expense_bp

def create_app():
    app = Flask(__name__)
    
    # Configurações
    app.config.from_object(Config)
    
    # Inicializa sessões
    Session(app)

    # Registrando os Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(expense_bp)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
