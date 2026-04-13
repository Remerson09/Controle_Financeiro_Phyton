from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from bson.objectid import ObjectId
from datetime import datetime
from models.expense_model import ExpenseModel
from models.user_model import UserModel
from models.category_model import CategoryModel
from utils.decorators import login_required

expense_bp = Blueprint('expense', __name__)

@expense_bp.route('/despesas')
@login_required
def listar_despesas():
    """Lista apenas as despesas do usuário autenticado."""
    user_id = session.get('user_id')
    
    # Busca apenas despesas do usuário
    despesas = ExpenseModel.get_by_user(user_id)
    categorias = CategoryModel.get_all()

    # Enriquece com informações de categoria
    for d in despesas:
        c = CategoryModel.get_by_id(d.get('id_categoria'))
        d['categoria_nome'] = c['nome'] if c else 'Sem Categoria'

    return render_template('despesas.html', despesas=despesas, categorias=categorias)

@expense_bp.route('/despesas/novo', methods=['POST'])
@login_required
def nova_despesa():
    """Cria nova despesa para o usuário autenticado."""
    user_id = session.get('user_id')
    descricao = request.form.get('descricao')
    valor = request.form.get('valor')
    id_categoria = request.form.get('id_categoria')

    if not descricao or not valor or not id_categoria:
        flash('Todos os campos são obrigatórios!', 'danger')
        return redirect(url_for('expense.listar_despesas'))

    try:
        ExpenseModel.create({
            'descricao': descricao,
            'valor': float(valor),
            'id_usuario': ObjectId(user_id),  # Sempre usa o usuário autenticado
            'id_categoria': ObjectId(id_categoria),
            'data': datetime.now()
        })
        flash('Despesa adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar despesa: {str(e)}', 'danger')
    
    return redirect(url_for('expense.listar_despesas'))

@expense_bp.route('/despesas/editar/<id>', methods=['GET', 'POST'])
@login_required
def editar_despesa(id):
    """Edita despesa apenas se pertencer ao usuário autenticado."""
    user_id = session.get('user_id')
    
    # Verifica se a despesa pertence ao usuário
    despesa = ExpenseModel.get_by_user_and_id(user_id, id)
    
    if not despesa:
        flash('Despesa não encontrada ou você não tem permissão para editá-la!', 'danger')
        return redirect(url_for('expense.listar_despesas'))
    
    if request.method == 'POST':
        try:
            update_data = {
                'descricao': request.form.get('descricao'),
                'valor': float(request.form.get('valor')),
                'id_categoria': ObjectId(request.form.get('id_categoria'))
            }
            ExpenseModel.update(id, update_data)
            flash('Despesa atualizada com sucesso!', 'success')
            return redirect(url_for('expense.listar_despesas'))
        except Exception as e:
            flash(f'Erro ao atualizar despesa: {str(e)}', 'danger')

    categorias = CategoryModel.get_by_type('despesa')
    return render_template('editar_despesa.html', despesa=despesa, categorias=categorias)

@expense_bp.route('/despesas/deletar/<id>')
@login_required
def deletar_despesa(id):
    """Deleta despesa apenas se pertencer ao usuário autenticado."""
    user_id = session.get('user_id')
    
    # Verifica se a despesa pertence ao usuário
    despesa = ExpenseModel.get_by_user_and_id(user_id, id)
    
    if not despesa:
        flash('Despesa não encontrada ou você não tem permissão para deletá-la!', 'danger')
        return redirect(url_for('expense.listar_despesas'))
    
    try:
        ExpenseModel.delete(id)
        flash('Despesa deletada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao deletar despesa: {str(e)}', 'danger')
    
    return redirect(url_for('expense.listar_despesas'))
