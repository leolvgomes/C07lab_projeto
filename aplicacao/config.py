# Configuração da conexão com o MySQL.
# O usuário "usr_aplicacao" é criado no final do script_imobiliaria.sql.
# Se preferir, dá para sobrescrever com variáveis de ambiente
# (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD) sem mexer no código.
import os

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "usr_aplicacao"),
    "password": os.getenv("DB_PASSWORD", "Aplicacao@2026"),
    "database": "projeto_imobiliaria",
}
