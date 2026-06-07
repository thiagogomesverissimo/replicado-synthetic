

sudo apt install tdsodbc

python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt 

As chaves estrangeiras não são rpelicadas, então comece gerando as chaves estrangeiras com:

relatorios.py


tsql -H cloud.fflch.usp.br -p 5005 -U fflchdev -P SENHA -D fflch

