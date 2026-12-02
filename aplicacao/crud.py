# CRUD genérico: funciona para qualquer entidade descrita em entidades.py.
from decimal import Decimal

from mysql.connector import Error

from conexao import executar_comando, executar_consulta
from entidades import Campo
from utils import confirmar, ler_opcao, ler_valor, mostrar_tabela


def tratar_erro(erro):
    """Traduz os erros mais comuns do MySQL para uma mensagem amigável."""
    mensagens = {
        1451: "Não é possível: existem registros ligados a este (chave estrangeira).",
        1217: "Não é possível: existem registros ligados a este (chave estrangeira).",
        1452: "Não é possível: o ID informado não existe na tabela relacionada.",
        1062: "Não é possível: já existe um registro com esse valor único.",
        1142: "O usuário do banco não tem permissão para essa operação.",
    }
    if getattr(erro, "errno", None) == 1644:
        # erro lançado por SIGNAL em trigger ou procedure do banco
        print(f"\nRegra do banco: {erro.msg}")
    else:
        print(f"\nErro: {mensagens.get(getattr(erro, 'errno', None), erro)}")


def escolher_campo(campos, titulo):
    print(f"\n{titulo}")
    for i, campo in enumerate(campos, start=1):
        print(f"  {i} - {campo.rotulo}")
    opcao = ler_opcao("Opção: ", [str(i) for i in range(1, len(campos) + 1)])
    return campos[int(opcao) - 1]


def montar_filtro(entidade):
    """Pergunta por qual atributo filtrar e devolve (trecho_where, parametros)."""
    campo = escolher_campo(entidade.campos_filtraveis(), "Filtrar por qual atributo?")
    col = campo.coluna

    if campo.tipo == "texto":
        valor = ler_valor(campo, aceitar_vazio=False)
        return f"{col} LIKE %s", [f"%{valor}%"]

    if campo.tipo == "decimal":
        print("Informe a faixa de valores (deixe vazio para não limitar).")
        minimo = ler_valor(Campo(col, "Valor mínimo", "decimal"), aceitar_vazio=True)
        maximo = ler_valor(Campo(col, "Valor máximo", "decimal"), aceitar_vazio=True)
        condicoes, parametros = [], []
        if minimo is not None:
            condicoes.append(f"{col} >= %s")
            parametros.append(minimo)
        if maximo is not None:
            condicoes.append(f"{col} <= %s")
            parametros.append(maximo)
        return (" AND ".join(condicoes) or "1 = 1"), parametros

    if campo.tipo == "datahora":
        dia = ler_valor(Campo(col, "Dia", "data"), aceitar_vazio=False)
        return f"DATE({col}) = %s", [dia]

    valor = ler_valor(campo)
    if valor is None:  # campo opcional deixado vazio -> procura os NULL
        return f"{col} IS NULL", []
    return f"{col} = %s", [valor]


# ---------------------------------------------------------------- READ

def listar_todos(conexao, entidade):
    sql = f"SELECT * FROM {entidade.tabela} ORDER BY {entidade.chave}"
    mostrar_tabela(*executar_consulta(conexao, sql))


def buscar_com_filtro(conexao, entidade):
    where, parametros = montar_filtro(entidade)
    sql = f"SELECT * FROM {entidade.tabela} WHERE {where} ORDER BY {entidade.chave}"
    mostrar_tabela(*executar_consulta(conexao, sql, parametros))


def mostrar_por_id(conexao, entidade, id_registro):
    sql = f"SELECT * FROM {entidade.tabela} WHERE {entidade.chave} = %s"
    colunas, linhas = executar_consulta(conexao, sql, [id_registro])
    mostrar_tabela(colunas, linhas)
    return len(linhas) > 0


# ---------------------------------------------------------------- CREATE

def inserir(conexao, entidade):
    print(f"\nNovo(a) {entidade.nome}:")
    valores = [ler_valor(campo) for campo in entidade.campos]
    colunas = ", ".join(c.coluna for c in entidade.campos)
    marcadores = ", ".join(["%s"] * len(entidade.campos))
    sql = f"INSERT INTO {entidade.tabela} ({colunas}) VALUES ({marcadores})"
    try:
        _, novo_id = executar_comando(conexao, sql, valores)
        print(f"\n{entidade.nome} cadastrado(a) com ID {novo_id}.")
        mostrar_por_id(conexao, entidade, novo_id)
    except Error as erro:
        tratar_erro(erro)


# ---------------------------------------------------------------- UPDATE

def atualizar(conexao, entidade):
    campo = escolher_campo(entidade.campos, "Qual atributo deseja alterar?")
    col = campo.coluna

    # Campos numéricos (valor, limite) também podem ser reajustados em %
    if campo.tipo == "decimal" and ler_opcao(
            "1 - Definir um novo valor\n2 - Reajustar em porcentagem\nOpção: ", ["1", "2"]) == "2":
        porcentagem = ler_valor(Campo(col, "Porcentagem (ex.: 5 ou -10)", "decimal"))
        set_sql = f"{col} = ROUND({col} * %s, 2)"
        set_parametros = [1 + porcentagem / Decimal(100)]
    else:
        novo_valor = ler_valor(campo)
        set_sql = f"{col} = %s"
        set_parametros = [novo_valor]

    print("\nAplicar a alteração em:")
    print("  1 - Um registro (filtro por ID)")
    print("  2 - Registros que atendem a um filtro")
    print("  3 - Todos os registros (sem filtro)")
    escopo = ler_opcao("Opção: ", ["1", "2", "3"])

    if escopo == "1":
        id_registro = ler_valor(entidade.campo_da_chave())
        where, where_parametros = f"{entidade.chave} = %s", [id_registro]
    elif escopo == "2":
        where, where_parametros = montar_filtro(entidade)
    else:
        if not confirmar(f"Isso vai alterar TODOS os registros de {entidade.tabela}. Confirma?"):
            print("Operação cancelada.")
            return
        where, where_parametros = None, []

    sql = f"UPDATE {entidade.tabela} SET {set_sql}"
    if where:
        sql += f" WHERE {where}"
    try:
        afetados, _ = executar_comando(conexao, sql, set_parametros + where_parametros)
        print(f"\n{afetados} registro(s) atualizado(s).")
        if escopo == "1":
            mostrar_por_id(conexao, entidade, id_registro)
    except Error as erro:
        tratar_erro(erro)


# ---------------------------------------------------------------- DELETE

def remover(conexao, entidade):
    """A remoção exige sempre o ID, para não apagar vários registros sem querer."""
    id_registro = ler_valor(entidade.campo_da_chave())
    if not mostrar_por_id(conexao, entidade, id_registro):
        return
    if not confirmar("Deseja mesmo excluir este registro?"):
        print("Operação cancelada.")
        return
    sql = f"DELETE FROM {entidade.tabela} WHERE {entidade.chave} = %s"
    try:
        afetados, _ = executar_comando(conexao, sql, [id_registro])
        print(f"\n{afetados} registro(s) excluído(s).")
    except Error as erro:
        tratar_erro(erro)


# ---------------------------------------------------------------- EXTRA

def agendar_pela_procedure(conexao):
    """Agenda uma visita chamando a procedure sp_agendar_visita do banco,
    que valida as regras de negócio antes de inserir."""
    id_cliente = ler_valor(Campo("idCliente", "ID do cliente", "inteiro"))
    id_imovel = ler_valor(Campo("idImovel", "ID do imóvel", "inteiro"))
    data = ler_valor(Campo("data_visita", "Data e hora da visita", "datahora"))
    cursor = conexao.cursor()
    try:
        cursor.callproc("sp_agendar_visita", (id_cliente, id_imovel, data))
        for resultado in cursor.stored_results():
            print(f"\n{resultado.fetchone()[0]}")
    except Error as erro:
        tratar_erro(erro)
    finally:
        cursor.close()
