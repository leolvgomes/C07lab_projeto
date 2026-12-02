# Funções de apoio: leitura de dados do teclado e exibição de tabelas no terminal.
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

LARGURA_MAXIMA = 45


def formatar(valor):
    if valor is None:
        return "-"
    if isinstance(valor, Decimal):
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    texto = str(valor)
    if len(texto) > LARGURA_MAXIMA:
        texto = texto[:LARGURA_MAXIMA - 3] + "..."
    return texto


def mostrar_tabela(colunas, linhas):
    """Imprime o resultado de um SELECT em forma de tabela."""
    if not linhas:
        print("\nNenhum registro encontrado.")
        return
    dados = [[formatar(v) for v in linha] for linha in linhas]
    larguras = [len(c) for c in colunas]
    for linha in dados:
        for i, valor in enumerate(linha):
            larguras[i] = max(larguras[i], len(valor))

    separador = "+-" + "-+-".join("-" * l for l in larguras) + "-+"
    print("\n" + separador)
    print("| " + " | ".join(c.ljust(larguras[i]) for i, c in enumerate(colunas)) + " |")
    print(separador)
    for linha in dados:
        print("| " + " | ".join(v.ljust(larguras[i]) for i, v in enumerate(linha)) + " |")
    print(separador)
    print(f"{len(linhas)} registro(s).")


def ler_opcao(mensagem, opcoes_validas):
    while True:
        opcao = input(mensagem).strip()
        if opcao in opcoes_validas:
            return opcao
        print("Opção inválida, tente de novo.")


def confirmar(mensagem):
    return input(f"{mensagem} (s/n): ").strip().lower() == "s"


def ler_valor(campo, aceitar_vazio=None):
    """Lê do teclado um valor no formato do campo e já converte para o tipo certo.
    Devolve None se o campo aceitar vazio e o usuário só apertar Enter."""
    if aceitar_vazio is None:
        aceitar_vazio = not campo.obrigatorio

    if campo.tipo == "opcao":
        for i, opcao in enumerate(campo.opcoes, start=1):
            print(f"  {i} - {opcao}")

    dicas = {"data": " (dd/mm/aaaa)", "datahora": " (dd/mm/aaaa hh:mm)"}
    while True:
        texto = input(f"{campo.rotulo}{dicas.get(campo.tipo, '')}: ").strip()
        if texto == "":
            if aceitar_vazio:
                return None
            print("Campo obrigatório.")
            continue
        try:
            return converter(campo, texto)
        except ValueError as erro:
            print(f"Valor inválido: {erro}")


def converter(campo, texto):
    if campo.tipo == "texto":
        if campo.digitos and not (texto.isdigit() and len(texto) == campo.digitos):
            raise ValueError(f"digite exatamente {campo.digitos} números")
        return texto
    if campo.tipo == "inteiro":
        if not texto.isdigit():
            raise ValueError("digite um número inteiro")
        return int(texto)
    if campo.tipo == "decimal":
        try:
            # aceita "450000", "450000.50" ou "450.000,50"
            if "," in texto:
                texto = texto.replace(".", "").replace(",", ".")
            return Decimal(texto)
        except InvalidOperation:
            raise ValueError("digite um número, ex.: 450000.00")
    if campo.tipo == "data":
        return datetime.strptime(texto, "%d/%m/%Y").date()
    if campo.tipo == "datahora":
        return datetime.strptime(texto, "%d/%m/%Y %H:%M")
    if campo.tipo == "opcao":
        if texto.isdigit() and 1 <= int(texto) <= len(campo.opcoes):
            return campo.opcoes[int(texto) - 1]
        if texto in campo.opcoes:
            return texto
        raise ValueError("escolha uma das opções da lista")
    return texto
