@app.route("/categorias")
def categorias():
sql = "SELECT ID_Categoria AS ID, Categoria FROM categorias ORDER BY Categoria"
return render_template("tabela.html", titulo="Categorias", dados consultar(sql))
@app.route("/locais")
def locais():
sql =
SELECT ID_Local AS ID, Cidade, Estado, Regiao
FROM locais
ORDER BY Estado, Cidade
return render_template("tabela.html", titulo="Locais", dados consultar(sql)) 

@app.route("/clientes")
def clientes():
busca = request.args.get("busca", "").strip()
sql =
SELECT ID_Cliente AS ID, Nome, Sobrenome, Email
FROM clientes
WHERE CONCAT (Nome, Sobrenome) LIKE %s
ORDER BY Nome, Sobrenome
dados = consultar (sql, (f"%{busca}%",))
return render_template("tabela.html", titulo="Clientes", dados dados, busca=busca,
vazio="Nenhum cliente com esse nome.")