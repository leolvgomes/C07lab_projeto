# Descrição das 5 entidades do banco (tabela, chave primária e colunas).
# O CRUD em crud.py é genérico e usa estas definições para montar os comandos SQL.
# Os nomes de tabela e coluna vêm sempre daqui (nunca do que o usuário digita).


class Campo:
    def __init__(self, coluna, rotulo, tipo, obrigatorio=True, opcoes=None, digitos=None):
        self.coluna = coluna            # nome da coluna no MySQL
        self.rotulo = rotulo            # texto mostrado no menu
        self.tipo = tipo                # texto, inteiro, decimal, data, datahora, opcao
        self.obrigatorio = obrigatorio  # False = aceita NULL
        self.opcoes = opcoes or []      # valores do ENUM
        self.digitos = digitos          # quantidade exata de dígitos (ex.: CPF)


class Entidade:
    def __init__(self, nome, plural, tabela, chave, campos):
        self.nome = nome
        self.plural = plural
        self.tabela = tabela
        self.chave = chave
        self.campos = campos

    def campo_da_chave(self):
        return Campo(self.chave, "ID", "inteiro")

    def campos_filtraveis(self):
        return [self.campo_da_chave()] + self.campos


ENTIDADES = [
    Entidade("Corretor", "Corretores", "corretor", "idCorretor", [
        Campo("nome", "Nome", "texto"),
        Campo("creci", "CRECI", "texto"),
        Campo("idgerente", "ID do gerente (vazio = sem gerente)", "inteiro", obrigatorio=False),
    ]),
    Entidade("Cliente", "Clientes", "cliente", "idCliente", [
        Campo("nome", "Nome", "texto"),
        Campo("cpf", "CPF (11 dígitos)", "texto", digitos=11),
        Campo("telefone", "Telefone", "texto", obrigatorio=False),
        Campo("limite_credito", "Limite de crédito", "decimal"),
    ]),
    Entidade("Imóvel", "Imóveis", "imovel", "idImovel", [
        Campo("endereco", "Endereço", "texto"),
        Campo("valor", "Valor", "decimal"),
        Campo("tipo", "Tipo", "opcao", opcoes=["Casa", "Apartamento", "Terreno"]),
        Campo("idCorretor", "ID do corretor responsável", "inteiro"),
    ]),
    Entidade("Contrato", "Contratos", "contrato", "idContrato", [
        Campo("valor_fechado", "Valor fechado", "decimal"),
        Campo("data_assinatura", "Data de assinatura", "data"),
        Campo("idImovel", "ID do imóvel", "inteiro"),
        Campo("idCliente", "ID do cliente", "inteiro"),
    ]),
    Entidade("Visita", "Visitas", "agenda_visita", "idVisita", [
        Campo("idCliente", "ID do cliente", "inteiro"),
        Campo("idImovel", "ID do imóvel", "inteiro"),
        Campo("data_visita", "Data e hora da visita", "datahora"),
        Campo("status_visita", "Status", "opcao", opcoes=["Agendada", "Realizada", "Cancelada"]),
    ]),
]
