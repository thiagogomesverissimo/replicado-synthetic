import os
from dotenv import load_dotenv
import pandas as pd
import pyodbc

from sdv.metadata import Metadata
from sdv.multi_table import HMASynthesizer

load_dotenv()
HOST = os.getenv("replicado_host")
PORT = os.getenv("replicado_port")
DB_NAME = os.getenv("replicado_dbname")
USER = os.getenv("replicado_user")
PASSWORD = os.getenv("replicado_password")

try:
    conn = pyodbc.connect(
        f"DRIVER=FreeTDS;"
        f"SERVER={HOST};"
        f"PORT={PORT};"
        f"DATABASE={DB_NAME};"
        f"UID={USER};"
        f"PWD={PASSWORD};"
    )
    cursor = conn.cursor()

    # pegando tabelas do replicado (estão em maiúsculas)
    query = "sp_tables"
    cursor.execute(query)
    tables = []
    for row in cursor:
        if row[3] == 'TABLE' and row[2].isupper():
            tables.append(row[2])


    table='PESSOA'
    #query = f"SELECT TOP 10 * FROM {table} ORDER BY NEWID()"
    query = f"SELECT TOP 50 * FROM {table}"
    cursor.execute(query)
    dados_brutos = [tuple(row) for row in cursor.fetchall()]
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(dados_brutos, columns=columns)
    df_pessoa = df.copy()
    print(df_pessoa)

    table='EMAILPESSOA'
    #query = f"SELECT TOP 50 * FROM {table} ORDER BY NEWID()"
    query = f"SELECT TOP 50 * FROM {table}"
    cursor.execute(query)
    dados_brutos = [tuple(row) for row in cursor.fetchall()]
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(dados_brutos, columns=columns)
    df_email = df.copy()

    # --- 1. Definir os Metadados ---
    # https://colab.research.google.com/drive/1L6i-JhJK9ROG-KFcyzT9G-8FC3L8y8Lc
    real_data = {
            'PESSOA': df_pessoa,
            'EMAILPESSOA': df_email
        }
    
    metadata = Metadata()

    metadata.detect_table_from_dataframe(
        table_name='PESSOA',
        data=df_pessoa
    )

    metadata.detect_table_from_dataframe(
        table_name='EMAILPESSOA',
        data=df_email
    )

    metadata.update_column(
        table_name='PESSOA',
        column_name='nompes',
        sdtype='name'
    )

    metadata.update_column(
        table_name='EMAILPESSOA',
        column_name='codema',
        sdtype='email'
    )

    metadata.update_column(table_name='PESSOA', column_name='codpes', sdtype='id')
    metadata.set_primary_key(table_name='PESSOA', column_name='codpes')
    
    # Cria o relacionamento de Chave Estrangeira entre as duas tabelas
    #metadata.add_relationship(
    #    parent_table_name='PESSOA',
    #    child_table_name='EMAILPESSOA',
    #    parent_primary_key='codpes',
    #    child_foreign_key='codpes'
    #)

    # Treinamento
    synthesizer = HMASynthesizer(metadata, locales=['pt_BR'])
    synthesizer.fit(real_data)

    # volume de dados 5 vezes maior que o original
    dados_sinteticos = synthesizer.sample(scale=.5)

    # Extraindo seus novos DataFrames artificiais prontos para uso
    df_pessoa_sintetico = dados_sinteticos['PESSOA']
    df_email_sintetico = dados_sinteticos['EMAILPESSOA']

    print("Amostra da tabela PESSOA sintética:")


    pd.set_option('display.max_rows', None)
    #pd.set_option('display.max_columns', None)
    #pd.set_option('display.width', None)
    #pd.set_option('display.max_colwidth', None)

    print(df_pessoa_sintetico)

    #df_tables = pd.read_sql_query(query, conn)
    #df_tables = df_tables[df_tables['table_name'].str.isupper()]
    #tables = df_tables['table_name'].tolist()
    #print(tables)

    #data = {}
    #for table in tables:
    #    query = f"SELECT TOP 5 * FROM {table} ORDER BY NEWID()"   
    #    data[table] = pd.read_sql_query(query, conn)
    #    print(data[table].head())

    #query = "SELECT TOP 5 * FROM PESSOA ORDER BY NEWID()"

    #query = "SELECT TOP 5 * FROM UNIDADEFISCAL"
    #cursor = conn.cursor()
    #cursor.execute(query)
    
    #columns = [desc[0] for desc in cursor.description]

    #dados = []

    #for row in cursor:
    #    registro = dict(zip(columns, row))
    #    dados.append(registro)

    #df = pd.DataFrame(dados)

    #print(df.head())

except pyodbc.Error as e:
    print(f"Erro na conexão: {e}")

finally:
    if conn:
        conn.close()