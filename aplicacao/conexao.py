# Parte que faz a conexão da aplicação com o banco de dados MySQL.
import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG


def conectar():
    """Abre a conexão com o banco projeto_imobiliaria."""
    try:
        conexao = mysql.connector.connect(**DB_CONFIG)
        # autocommit ligado: cada INSERT/UPDATE/DELETE é gravado na hora,
        # e cada SELECT enxerga o que foi alterado no Workbench.
        # (Com ele desligado, a conexão ficaria presa numa transação aberta
        # e não veria as mudanças feitas "do outro lado".)
        conexao.autocommit = True
        return conexao
    except Error as erro:
        print(f"Erro ao conectar no MySQL: {erro}")
        return None


def executar_consulta(conexao, sql, parametros=None):
    """Executa um SELECT e devolve (nomes_das_colunas, linhas)."""
    cursor = conexao.cursor()
    cursor.execute(sql, parametros or ())
    linhas = cursor.fetchall()
    colunas = [descricao[0] for descricao in cursor.description]
    cursor.close()
    return colunas, linhas


def executar_comando(conexao, sql, parametros=None):
    """Executa INSERT, UPDATE ou DELETE e devolve (linhas_afetadas, id_gerado).
    Os valores vão sempre como parâmetros (%s), nunca concatenados na string,
    o que evita SQL Injection."""
    cursor = conexao.cursor()
    cursor.execute(sql, parametros or ())
    resultado = (cursor.rowcount, cursor.lastrowid)
    cursor.close()
    return resultado
