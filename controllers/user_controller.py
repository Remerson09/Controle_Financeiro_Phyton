from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user_model import UserModel
from utils.decorators import login_required

user_bp = Blueprint('user', __name__)

@user_bp.route('/perfil')
@login_required
def perfil_usuario():
    """Mostra o perfil do usuário autenticado."""
    user_id = session.get('user_id')
    usuario = UserModel.get_by_id(user_id)
    
    if not usuario:
        flash('Usuário não encontrado!', 'danger')
        return redirect(url_for('main.dashboard'))
    
    return render_template('perfil_usuario.html', usuario=usuario)

@user_bp.route('/perfil/editar', methods=['GET', 'POST'])
@login_required
def editar_perfil():
    """Edita o perfil do usuário autenticado."""
    user_id = session.get('user_id')
    usuario = UserModel.get_by_id(user_id)
    
    if not usuario:
        flash('Usuário não encontrado!', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha_atual = request.form.get('senha_atual')
        nova_senha = request.form.get('nova_senha')
        confirmar_senha = request.form.get('confirmar_senha')
        
        # Validações
        if not nome or not email:
            flash('Nome e email são obrigatórios!', 'danger')
            return redirect(url_for('user.editar_perfil'))
        
        # Se quer mudar senha, valida
        if nova_senha:
            # Verifica senha atual
            from utils.auth_utils import verify_password
            if not verify_password(usuario['senha'], senha_atual):
                flash('Senha atual incorreta!', 'danger')
                return redirect(url_for('user.editar_perfil'))
            
            if nova_senha != confirmar_senha:
                flash('As novas senhas não conferem!', 'danger')
                return redirect(url_for('user.editar_perfil'))
            
            if len(nova_senha) < 6:
                flash('A nova senha deve ter pelo menos 6 caracteres!', 'danger')
                return redirect(url_for('user.editar_perfil'))
            
            update_data = {
                'nome': nome,
                'email': email,
                'senha': nova_senha
            }
        else:
            update_data = {
                'nome': nome,
                'email': email
            }
        
        try:
            UserModel.update(user_id, update_data)
            
            # Atualiza a sessão
            session['user_name'] = nome
            session['user_email'] = email
            
            flash('Perfil atualizado com sucesso!', 'success')
            return redirect(url_for('user.perfil_usuario'))
        except Exception as e:
            flash(f'Erro ao atualizar perfil: {str(e)}', 'danger')
            return redirect(url_for('user.editar_perfil'))
    
    return render_template('editar_perfil.html', usuario=usuario)
