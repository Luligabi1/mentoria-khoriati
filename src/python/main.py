from dotenv import load_dotenv
import os
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import basedosdados as bd
from google.cloud import bigquery


load_dotenv(dotenv_path="src/resources/.env", override=True)
uri = os.getenv("DB_URI").replace("<password>", os.getenv("DB_PASSWORD"))

# Create a new client and connect to the server
client = MongoClient(uri, server_api=ServerApi('1'))

# Send a ping to confirm a successful connection
try:
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)



client = bigquery.Client(project=os.getenv("CDG_ID"), location="southamerica-east1")

query = """
SELECT
    dados.ano as ano,
    dados.sigla_uf AS sigla_uf,
    diretorio_sigla_uf.nome AS sigla_uf_nome,
    dados.id_municipio AS id_municipio,
    diretorio_id_municipio.nome AS id_municipio_nome
FROM `basedosdados.br_me_rais.microdados_estabelecimentos` AS dados
LEFT JOIN (SELECT DISTINCT sigla,nome  FROM `basedosdados.br_bd_diretorios_brasil.uf`) AS diretorio_sigla_uf
    ON dados.sigla_uf = diretorio_sigla_uf.sigla
LEFT JOIN (SELECT DISTINCT id_municipio,nome  FROM `basedosdados.br_bd_diretorios_brasil.municipio`) AS diretorio_id_municipio
    ON dados.id_municipio = diretorio_id_municipio.id_municipio
LIMIT 10
"""

df = client.query(query).to_dataframe()

# Converter para JSON
json_result = df.to_dict(orient="records")
print(json_result[:5])