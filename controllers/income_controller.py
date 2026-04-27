from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from bson.objectid import ObjectId
from datetime import datetime
from models.income_model import IncomeModel
from models.user_model import UserModel
from models.category_model import CategoryModel
from utils.decorators import login_required

income_bp = Blueprint('income', __name__)

@income_bp.route('/receitas')
@login_required
def listar_receitas():
    """Lista apenas as receitas do usuário autenticado."""
    user_id = session.get('user_id')
    
    # Busca apenas receitas do usuário
    receitas = IncomeModel.get_by_user(user_id)
    categorias = CategoryModel.get_all()

    # Enriquece com informações de categoria
    for r in receitas:
        c = CategoryModel.get_by_id(r.get('id_categoria'))
        r['categoria_nome'] = c['nome'] if c else 'Sem Categoria'

    return render_template('receitas.html', receitas=receitas, categorias=categorias)

@income_bp.route('/receitas/novo', methods=['POST'])
@login_required
def nova_receita():
    """Cria nova receita para o usuário autenticado."""
    user_id = session.get('user_id')
    descricao = request.form.get('descricao')
    valor = request.form.get('valor')
    categoria_id = request.form.get('categoria_id')

    if not descricao or not valor or not categoria_id:
        flash('Todos os campos são obrigatórios!', 'danger')
        return redirect(url_for('income.listar_receitas'))

    try:
        # Converte para ObjectId apenas se estiver usando MongoDB
        id_user = ObjectId(user_id) if session.get('db_type') == 'mongodb' else user_id
        id_cat = ObjectId(categoria_id) if session.get('db_type') == 'mongodb' else categoria_id

        IncomeModel.create({
            'descricao': descricao,
            'valor': float(valor),
            'id_usuario': id_user,
            'id_categoria': id_cat,
            'data': datetime.now()
        })
        flash('Receita adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar receita: {str(e)}', 'danger')
    
    return redirect(url_for('income.listar_receitas'))

@income_bp.route('/receitas/editar/<id>', methods=['GET', 'POST'])
@login_required
def editar_receita(id):
    """Edita receita apenas se pertencer ao usuário autenticado."""
    user_id = session.get('user_id')
    
    # Verifica se a receita pertence ao usuário
    receita = IncomeModel.get_by_user_and_id(user_id, id)
    
    if not receita:
        flash('Receita não encontrada ou você não tem permissão para editá-la!', 'danger')
        return redirect(url_for('income.listar_receitas'))
    
    if request.method == 'POST':
        try:
            cat_id = request.form.get('id_categoria')
            id_cat = ObjectId(cat_id) if session.get('db_type') == 'mongodb' else cat_id
            
            update_data = {
                'descricao': request.form.get('descricao'),
                'valor': float(request.form.get('valor')),
                'id_categoria': id_cat
            }
            IncomeModel.update(id, update_data)
            flash('Receita atualizada com sucesso!', 'success')
            return redirect(url_for('income.listar_receitas'))
        except Exception as e:
            flash(f'Erro ao atualizar receita: {str(e)}', 'danger')

    categorias = CategoryModel.get_by_type('receita')
    return render_template('editar_receita.html', receita=receita, categorias=categorias)

@income_bp.route('/receitas/deletar/<id>')
@login_required
def deletar_receita(id):
    """Deleta receita apenas se pertencer ao usuário autenticado."""
    user_id = session.get('user_id')
    
    # Verifica se a receita pertence ao usuário
    receita = IncomeModel.get_by_user_and_id(user_id, id)
    
    if not receita:
        flash('Receita não encontrada ou você não tem permissão para deletá-la!', 'danger')
        return redirect(url_for('income.listar_receitas'))
    
    try:
        IncomeModel.delete(id)
        flash('Receita deletada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao deletar receita: {str(e)}', 'danger')
    
    return redirect(url_for('income.listar_receitas'))
