
from decimal import Decimal

from flask import Flask, abort, render_template, request
from mysql.connector import Error

from conexao import consultar, consultar_um

app = Flask(__name__)

@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html") 

@app.route("/produtos")
def produtos():
    busca = request.args.get("busca", "").strip() 
    sql = """
        SELECT 
	    p.ID_Produto AS ID,
	    p.Nome_Produto AS Produto, 
	    c.Categoria,
	    p.Preco_Unit AS Preco 
        FROM produtos AS p 
	    INNER JOIN categorias AS c ON c.ID_Categoria = p.ID_Categoria 
        WHERE p.Nome_Produto LIKE '%s' 
        ORDER BY p.Nome_Produto
    """
    dados  = consultar(sql, (f"%{busca}%",))
    return render_template("tabela.html", titulo="Produtos", dados=dados, busca=busca)

@app.errorhandler(Error)
def erro_banco(erro): 
    """Qualquer erro de banco fora de um formulário cai aqui.""" 
    app.logger.error("Falha MySQL %s", erro.errno) 
    mensagem = ("Falha MySQL %s", erro.errno)
    return render_template("erro.html", mensagem=mensagem), 503

@app.route("/categorias")
def categorias():
    sql = "SELECT ID_Categoria AS ID, Categoria FROM categorias ORDER BY Categoria"
    return render_template("tabela.html", titulo="Categorias", dados=consultar(sql))

@app.route("/locais")
def locais():
    sql = """
        SELECT ID_Local AS ID, Cidade, Estado, Regiao
        FROM locais
        ORDER BY Estado, Cidade
    """
    return render_template("tabela.html", titulo="Locais", dados=consultar(sql))

@app.route("/clientes")
def clientes():
    busca = request.args.get("busca", "").strip()
    sql = """
        SELECT ID_Cliente AS ID, Nome, Sobrenome, Email
        FROM clientes
        WHERE CONCAT(Nome, ' ', Sobrenome) LIKE %s
        ORDER BY Nome, Sobrenome
    """
    dados = consultar(sql, (f"%{busca}%",))
    return render_template("tabela.html", titulo="Clientes", dados=dados, busca=busca,
                           vazio="Nenhum cliente com esse nome.")


@app.route("/lojas")
def lojas():
    sql = """
        SELECT l.ID_Loja AS ID, l.Loja, loc.Cidade, loc.Estado
        FROM lojas AS l
        INNER JOIN locais AS loc ON loc.ID_Local = l.ID_Local
        ORDER BY l.Loja
    """
    return render_template("tabela.html", titulo="Lojas", dados=consultar(sql))

@app.route("/vendedores")
def vendedores():
    sql = """
        SELECT v.ID_Vendedor AS ID, v.Nome, v.Email, l.Loja
        FROM vendedores AS v
        INNER JOIN lojas AS l ON l.ID_Loja = v.ID_Loja
        ORDER BY v.Nome
    """
    return render_template("tabela.html", titulo="Vendedores", dados=consultar(sql),
                           vazio="Nenhum vendedor cadastrado.")


@app.route("/pedidos")
def pedidos():
    sql = """
        SELECT p.ID_Pedido AS ID, p.Data_Pedido AS Data,
               CONCAT(c.Nome, ' ', c.Sobrenome) AS Cliente,
               l.Loja, v.Nome AS Vendedor, s.Descricao AS Status,
               p.Valor_Total AS Total, p.Origem_Registro AS Origem
        FROM pedidos AS p
        INNER JOIN clientes AS c ON c.ID_Cliente = p.ID_Cliente
        INNER JOIN lojas AS l ON l.ID_Loja = p.ID_Loja
        INNER JOIN status_pedido AS s ON s.ID_Status = p.ID_Status
        LEFT JOIN vendedores AS v ON v.ID_Vendedor = p.ID_Vendedor
        ORDER BY p.ID_Pedido DESC
        LIMIT 100
    """
    return render_template("tabela.html", titulo="Pedidos (100 mais recentes)",
                           dados=consultar(sql), detalhe="pedido_detalhe")


@app.route("/pedidos/<int:ident>")
def pedido_detalhe(ident):
    pedido = consultar_um("""
        SELECT p.ID_Pedido, p.Data_Pedido, p.Valor_Total, p.Origem_Registro,
               CONCAT(c.Nome, ' ', c.Sobrenome) AS Cliente, l.Loja,
               v.Nome AS Vendedor, s.Descricao AS Status
        FROM pedidos AS p
        INNER JOIN clientes AS c ON c.ID_Cliente = p.ID_Cliente
        INNER JOIN lojas AS l ON l.ID_Loja = p.ID_Loja
        INNER JOIN status_pedido AS s ON s.ID_Status = p.ID_Status
        LEFT JOIN vendedores AS v ON v.ID_Vendedor = p.ID_Vendedor
        WHERE p.ID_Pedido = %s
    """, (ident,))
    if pedido is None:
        abort(404)
    itens = consultar("""
        SELECT pr.Nome_Produto AS Produto, i.Quantidade, i.Preco_Unit AS Preco,
               i.Desconto_Valor AS Desconto,
               i.Quantidade * i.Preco_Unit - i.Desconto_Valor + i.Ajuste_Valor AS Subtotal
        FROM itens_pedido AS i
        INNER JOIN produtos AS pr ON pr.ID_Produto = i.ID_Produto
        WHERE i.ID_Pedido = %s
        ORDER BY i.ID_Item
    """, (ident,))
    pagamentos = consultar("""
        SELECT pg.ID_Pagamento AS ID, f.Descricao AS Forma, s.Descricao AS Status,
               pg.Valor_Pagamento AS Valor, pg.Data_Pagamento AS Data
        FROM pagamentos AS pg
        INNER JOIN formas_pagamento AS f ON f.ID_Forma = pg.ID_Forma
        INNER JOIN status_pagamento AS s ON s.ID_Status = pg.ID_Status
        WHERE pg.ID_Pedido = %s
        ORDER BY pg.ID_Pagamento
    """, (ident,))
    soma_itens = sum((i["Subtotal"] for i in itens), Decimal("0.00"))
    return render_template("pedido.html", pedido=pedido, itens=itens,
                           pagamentos=pagamentos, soma_itens=soma_itens)