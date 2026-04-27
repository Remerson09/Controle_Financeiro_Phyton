from flask import Blueprint, render_template, session, redirect, url_for
from utils.decorators import login_required
from models.expense_model import ExpenseModel
from models.income_model import IncomeModel
from models.category_model import CategoryModel
from models.user_model import UserModel
from datetime import datetime, timedelta
from bson.objectid import ObjectId

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Redireciona para dashboard se autenticado, senão para login."""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard personalizado do usuário com resumo de gastos."""
    user_id = session.get('user_id')
    user_name = session.get('user_name')
    db_type = session.get('db_type', 'mongodb')
    
    # Busca despesas do usuário
    despesas = ExpenseModel.get_by_user(user_id)
    receitas = IncomeModel.get_by_user(user_id)
    
    # Enriquece dados com informações de categoria (se já não estiverem enriquecidos pelo model Neo4j)
    for despesa in despesas:
        if 'categoria_nome' not in despesa:
            cat_id = despesa.get('id_categoria')
            if cat_id:
                if db_type == 'mongodb':
                    cat_id = ObjectId(cat_id)
                categoria = CategoryModel.get_by_id(cat_id)
                despesa['categoria_nome'] = categoria.get('nome') if categoria else 'Sem categoria'
            else:
                despesa['categoria_nome'] = 'Sem categoria'
    
    for receita in receitas:
        if 'categoria_nome' not in receita:
            cat_id = receita.get('id_categoria')
            if cat_id:
                if db_type == 'mongodb':
                    cat_id = ObjectId(cat_id)
                categoria = CategoryModel.get_by_id(cat_id)
                receita['categoria_nome'] = categoria.get('nome') if categoria else 'Sem categoria'
            else:
                receita['categoria_nome'] = 'Sem categoria'
    
    # Calcula totais
    total_despesas = sum(float(d.get('valor', 0)) for d in despesas)
    total_receitas = sum(float(r.get('valor', 0)) for r in receitas)
    saldo = total_receitas - total_despesas
    
    hoje = datetime.now()
    
    # Filtra despesas do mês atual
    despesas_mes = []
    for d in despesas:
        data_d = d.get('data')
        if not data_d:
            continue
            
        try:
            if isinstance(data_d, str):
                # Tenta converter string ISO para datetime
                dt = datetime.fromisoformat(data_d.replace('Z', '+00:00'))
            else:
                dt = data_d
                
            if dt.month == hoje.month and dt.year == hoje.year:
                despesas_mes.append(d)
        except:
            continue
    
    total_despesas_mes = sum(float(d.get('valor', 0)) for d in despesas_mes)
    
    # Gastos por categoria (últimas 5)
    gastos_categoria = {}
    for despesa in despesas:
        cat_nome = despesa.get('categoria_nome', 'Sem categoria')
        valor = float(despesa.get('valor', 0))
        gastos_categoria[cat_nome] = gastos_categoria.get(cat_nome, 0) + valor
    
    gastos_ordenados = sorted(gastos_categoria.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return render_template('dashboard.html',
                         user_name=user_name,
                         total_despesas=total_despesas,
                         total_receitas=total_receitas,
                         saldo=saldo,
                         total_despesas_mes=total_despesas_mes,
                         despesas_recentes=despesas[-5:] if despesas else [],
                         receitas_recentes=receitas[-5:] if receitas else [],
                         gastos_categoria=gastos_ordenados)
