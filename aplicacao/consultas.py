# Consultas com JOIN, uma para cada tipo de relacionamento, e as views do banco.
from conexao import executar_consulta
from utils import mostrar_tabela

CONSULTAS = [
    (
        "JOIN 1:1 - Contrato x Imóvel (desconto negociado)",
        """
        SELECT ct.idContrato, im.endereco, im.valor AS valor_anunciado,
               ct.valor_fechado,
               ROUND((1 - ct.valor_fechado / im.valor) * 100, 2) AS desconto_pct
        FROM contrato ct
        INNER JOIN imovel im ON im.idImovel = ct.idImovel
        ORDER BY ct.idContrato
        """,
    ),
    (
        "JOIN 1:N - Corretor x Imóveis (carteira de cada corretor)",
        """
        SELECT co.nome AS corretor, COUNT(im.idImovel) AS qtd_imoveis,
               COUNT(ct.idContrato) AS qtd_fechados,
               IFNULL(SUM(im.valor), 0) AS valor_carteira,
               IFNULL(SUM(fn_calcula_comissao(ct.valor_fechado)), 0) AS comissao_total
        FROM corretor co
        LEFT JOIN imovel im ON im.idCorretor = co.idCorretor
        LEFT JOIN contrato ct ON ct.idImovel = im.idImovel
        GROUP BY co.idCorretor, co.nome
        ORDER BY comissao_total DESC
        """,
    ),
    (
        "JOIN 1:N (autorrelacionamento) - Gerente x Corretores da equipe",
        """
        SELECT g.nome AS gerente, c.nome AS corretor, c.creci
        FROM corretor c
        INNER JOIN corretor g ON g.idCorretor = c.idgerente
        ORDER BY g.nome, c.nome
        """,
    ),
    (
        "JOIN N:M - Cliente x Imóvel pela agenda de visitas",
        """
        SELECT av.idVisita, cl.nome AS cliente, im.endereco AS imovel,
               av.data_visita, av.status_visita, co.nome AS corretor,
               CASE WHEN ct.idContrato IS NOT NULL THEN 'Sim' ELSE 'Não' END AS fechou
        FROM agenda_visita av
        INNER JOIN cliente cl ON cl.idCliente = av.idCliente
        INNER JOIN imovel im ON im.idImovel = av.idImovel
        INNER JOIN corretor co ON co.idCorretor = im.idCorretor
        LEFT JOIN contrato ct ON ct.idImovel = av.idImovel AND ct.idCliente = av.idCliente
        ORDER BY av.data_visita
        """,
    ),
    (
        "View vw_contratos_detalhados (contratos com comissão)",
        "SELECT * FROM vw_contratos_detalhados ORDER BY idContrato",
    ),
    (
        "View vw_imoveis_disponiveis (imóveis sem contrato)",
        "SELECT * FROM vw_imoveis_disponiveis ORDER BY idImovel",
    ),
]


def executar(conexao, indice):
    titulo, sql = CONSULTAS[indice]
    print(f"\n=== {titulo} ===")
    mostrar_tabela(*executar_consulta(conexao, sql))
