from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.category_model import CategoryModel
from utils.decorators import login_required

category_bp = Blueprint('category', __name__)

@category_bp.route('/categorias')
@login_required
def listar_categorias():
    categorias = CategoryModel.get_all()
    return render_template('categorias.html', categorias=categorias)

@category_bp.route('/categorias/cadastrar')
@login_required
def pagina_cadastrar_categoria():
    return render_template('cadastrar_categoria.html')

@category_bp.route('/categorias/novo', methods=['POST'])
@login_required
def nova_categoria():
    nome = request.form.get('nome')
    tipo = request.form.get('tipo')

    if nome and tipo:
        CategoryModel.create({
            'nome': nome,
            'tipo': tipo
        })
    return redirect(url_for('category.listar_categorias'))

@category_bp.route('/categorias/editar/<id>', methods=['GET', 'POST'])
@login_required
def editar_categoria(id):
    if request.method == 'POST':
        nome = request.form.get('nome')
        tipo = request.form.get('tipo')

        update_data = {}
        if nome: update_data['nome'] = nome
        if tipo: update_data['tipo'] = tipo

        if update_data:
            CategoryModel.update(id, update_data)
        return redirect(url_for('category.listar_categorias'))

    categoria = CategoryModel.get_by_id(id)
    return render_template('editar_categoria.html', categoria=categoria)

@category_bp.route('/categorias/deletar/<id>')
@login_required
def deletar_categoria(id):
    CategoryModel.delete(id)
    return redirect(url_for('category.listar_categorias'))
