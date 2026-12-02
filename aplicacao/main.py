# Sistema de Gestão Comercial Imobiliária - C07 - 3ª Entrega
# Integrantes: Gabriel Westin Generoso Pontes - 635/L2
#              Leonardo Oliveira Gomes - 662/L2
#
# Para rodar:  pip install -r requirements.txt
#              python aplicacao/main.py
import os

from mysql.connector import Error

import consultas
import crud
from conexao import conectar
from entidades import ENTIDADES
from utils import ler_opcao


def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def menu_entidade(conexao, entidade):
    while True:
        print(f"\n===== {entidade.nome.upper()} ({entidade.tabela}) =====")
        print("1 - Listar todos")
        print("2 - Buscar com filtro")
        print("3 - Cadastrar")
        print("4 - Atualizar")
        print("5 - Excluir (por ID)")
        validas = ["0", "1", "2", "3", "4", "5"]
        if entidade.tabela == "agenda_visita":
            print("6 - Agendar visita pela procedure sp_agendar_visita")
            validas.append("6")
        print("0 - Voltar")

        opcao = ler_opcao("Opção: ", validas)
        try:
            if opcao == "1":
                crud.listar_todos(conexao, entidade)
            elif opcao == "2":
                crud.buscar_com_filtro(conexao, entidade)
            elif opcao == "3":
                crud.inserir(conexao, entidade)
            elif opcao == "4":
                crud.atualizar(conexao, entidade)
            elif opcao == "5":
                crud.remover(conexao, entidade)
            elif opcao == "6":
                crud.agendar_pela_procedure(conexao)
            else:
                return
        except Error as erro:
            crud.tratar_erro(erro)


def menu_consultas(conexao):
    while True:
        print("\n===== CONSULTAS (JOINs e Views) =====")
        for i, (titulo, _) in enumerate(consultas.CONSULTAS, start=1):
            print(f"{i} - {titulo}")
        print("0 - Voltar")
        validas = [str(i) for i in range(len(consultas.CONSULTAS) + 1)]
        opcao = ler_opcao("Opção: ", validas)
        if opcao == "0":
            return
        try:
            consultas.executar(conexao, int(opcao) - 1)
        except Error as erro:
            crud.tratar_erro(erro)


def main():
    conexao = conectar()
    if conexao is None:
        return
    print("Conectado ao banco projeto_imobiliaria!")

    try:
        while True:
            limpar_tela()
            print("========== IMOBILIÁRIA - MENU PRINCIPAL ==========")
            for i, entidade in enumerate(ENTIDADES, start=1):
                print(f"{i} - Gerenciar {entidade.plural}")
            print(f"{len(ENTIDADES) + 1} - Consultas (JOINs e Views)")
            print("0 - Sair")
            validas = [str(i) for i in range(len(ENTIDADES) + 2)]
            opcao = ler_opcao("Opção: ", validas)

            if opcao == "0":
                break
            if int(opcao) <= len(ENTIDADES):
                menu_entidade(conexao, ENTIDADES[int(opcao) - 1])
            else:
                menu_consultas(conexao)
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        conexao.close()
        print("Conexão encerrada. Até mais!")


if __name__ == "__main__":
    main()
