from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user_model import UserModel
from bson.objectid import ObjectId

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login."""
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        
        if not email or not senha:
            flash('Email e senha são obrigatórios!', 'danger')
            return redirect(url_for('auth.login'))
        
        # Define o tipo de banco na sessão ANTES de autenticar
        db_type = request.form.get('db_type', 'mongodb')
        session['db_type'] = db_type

        # Autentica o usuário
        user = UserModel.authenticate(email, senha)
        
        if user:
            # Armazena dados na sessão
            session['user_id'] = str(user['_id'])
            session['user_name'] = user.get('nome', 'Usuário')
            session['user_email'] = user.get('email')
            session.permanent = True
            
            flash(f'Bem-vindo, {user.get("nome")}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Email ou senha incorretos!', 'danger')
            return redirect(url_for('auth.login'))
    
    return render_template('login.html')


@auth_bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    """Página de cadastro de novo usuário."""
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')
        confirmar_senha = request.form.get('confirmar_senha')
        
        # Validações
        if not nome or not email or not senha or not confirmar_senha:
            flash('Todos os campos são obrigatórios!', 'danger')
            return redirect(url_for('auth.cadastro'))
        
        if senha != confirmar_senha:
            flash('As senhas não conferem!', 'danger')
            return redirect(url_for('auth.cadastro'))
        
        if len(senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres!', 'danger')
            return redirect(url_for('auth.cadastro'))
        
        # Define o tipo de banco na sessão para a criação
        db_type = request.form.get('db_type', 'mongodb')
        session['db_type'] = db_type

        # Verifica se email já existe
        if UserModel.get_by_email(email):
            flash('Este email já está cadastrado!', 'danger')
            return redirect(url_for('auth.cadastro'))
        
        # Cria novo usuário
        try:
            UserModel.create({
                'nome': nome,
                'email': email,
                'senha': senha  # Será criptografada no model
            })
            flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash(f'Erro ao cadastrar: {str(e)}', 'danger')
            return redirect(url_for('auth.cadastro'))
    
    return render_template('cadastro.html')


@auth_bp.route('/logout')
def logout():
    """Faz logout do usuário."""
    session.clear()
    flash('Você foi desconectado com sucesso!', 'info')
    return redirect(url_for('auth.login'))
