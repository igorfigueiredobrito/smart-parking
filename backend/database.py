import sqlite3

DB_PATH = 'database.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabela de status atual das vagas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vagas (
            id TEXT PRIMARY KEY,
            disponivel INTEGER
        )
    ''')
    
    # Tabela de histórico (registros de estacionamento com placa e valores)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vaga_id TEXT,
            placa TEXT,
            horario_entrada DATETIME,
            horario_saida DATETIME,
            valor_pago REAL,
            FOREIGN KEY (vaga_id) REFERENCES vagas(id)
        )
    ''')

    # Inserir vagas iniciais se a tabela estiver vazia
    cursor.execute("SELECT COUNT(*) FROM vagas")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO vagas (id, disponivel) VALUES ('VAGA 01', 1)")
        cursor.execute("INSERT INTO vagas (id, disponivel) VALUES ('VAGA 02', 1)")
        print("Vagas iniciais (VAGA 01 e VAGA 02) inseridas no banco de dados.")
        
    conn.commit()
    conn.close()
    print("Banco de dados SQLite inicializado com sucesso.")

if __name__ == '__main__':
    init_db()
