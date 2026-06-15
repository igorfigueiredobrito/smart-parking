from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import datetime
import math
import cv2
import pytesseract
import random
import time

app = Flask(__name__)
CORS(app)

DB_PATH = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def calcular_valor(entrada, saida):
    """
    Regra: R$ 12,00 o 1º minuto e R$ 4,00 por cada minuto extra.
    """
    fmt = "%Y-%m-%d %H:%M:%S"
    t_entrada = datetime.datetime.strptime(entrada, fmt)
    t_saida = datetime.datetime.strptime(saida, fmt)
    
    delta = t_saida - t_entrada
    minutos_totais = math.ceil(delta.total_seconds() / 60)
    
    if minutos_totais <= 0:
        minutos_totais = 1
        
    if minutos_totais <= 1:
        return 12.00
    else:
        return 12.00 + ((minutos_totais - 1) * 4.00)

@app.route('/api/vagas', methods=['GET'])
def listar_vagas():
    conn = get_db_connection()
    vagas = conn.execute('SELECT * FROM vagas').fetchall()
    conn.close()
    
    # Retorna o status das vagas de forma parecida com o antigo Node.js
    vagas_list = [{"id": row["id"], "disponivel": bool(row["disponivel"])} for row in vagas]
    return jsonify(vagas_list)

@app.route('/api/vagas/<string:id>', methods=['POST'])
def atualizar_vaga(id):
    dados = request.get_json()
    if not dados or 'disponivel' not in dados:
        return jsonify({"error": "Campo 'disponivel' (booleano) é obrigatório."}), 400
        
    disponivel = bool(dados['disponivel'])
    placa_recebida = dados.get('placa', 'DESCONHECIDA')
    
    conn = get_db_connection()
    vaga_atual = conn.execute('SELECT disponivel FROM vagas WHERE id = ?', (id,)).fetchone()
    
    if not vaga_atual:
        conn.close()
        return jsonify({"error": "Vaga não encontrada"}), 404
        
    status_anterior_disponivel = bool(vaga_atual["disponivel"])

    # LÓGICA: Vaga estava livre e o carro estacionou (disponivel agora é false)
    if status_anterior_disponivel and not disponivel:
        print(f"\n---> Carro detectado na {id}! Placa informada: {placa_recebida}")
        agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Registra entrada no banco
        conn.execute('''
            INSERT INTO registros (vaga_id, placa, horario_entrada)
            VALUES (?, ?, ?)
        ''', (id, placa_recebida, agora))
        
        # Ocupa a vaga
        conn.execute('UPDATE vagas SET disponivel = 0 WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        
        return jsonify({
            "message": "Entrada registrada com sucesso.",
            "id": id,
            "disponivel": False,
            "placa": placa_recebida
        })

    # LÓGICA: Vaga estava ocupada e o carro saiu (disponivel agora é true)
    elif not status_anterior_disponivel and disponivel:
        print(f"\n<--- Carro saiu da {id}!")
        agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Encontra o ticket em aberto dessa vaga
        registro_aberto = conn.execute('''
            SELECT id, horario_entrada, placa FROM registros 
            WHERE vaga_id = ? AND horario_saida IS NULL
            ORDER BY horario_entrada DESC LIMIT 1
        ''', (id,)).fetchone()
        
        valor = 0.0
        placa = "Desconhecida"
        
        if registro_aberto:
            entrada = registro_aberto["horario_entrada"]
            placa = registro_aberto["placa"]
            valor = calcular_valor(entrada, agora)
            
            # Atualiza a saída no banco
            conn.execute('''
                UPDATE registros SET horario_saida = ?, valor_pago = ?
                WHERE id = ?
            ''', (agora, valor, registro_aberto["id"]))
            print(f"Taxa Calculada: R$ {valor:.2f}")
            
        # Libera a vaga
        conn.execute('UPDATE vagas SET disponivel = 1 WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        
        return jsonify({
            "message": "Saída registrada.",
            "id": id,
            "disponivel": True,
            "valor_pago": valor,
            "placa": placa
        })

    conn.close()
    return jsonify({"message": "Status sem alteração.", "id": id, "disponivel": disponivel})

@app.route('/api/recibo/<string:id>', methods=['GET'])
def buscar_recibo(id):
    conn = get_db_connection()
    # Busca o último registro FINALIZADO para esta vaga
    recibo = conn.execute('''
        SELECT placa, horario_entrada, horario_saida, valor_pago FROM registros 
        WHERE vaga_id = ? AND horario_saida IS NOT NULL
        ORDER BY horario_saida DESC LIMIT 1
    ''', (id,)).fetchone()
    conn.close()
    
    if not recibo:
        return jsonify({"error": "Nenhum recibo encontrado."}), 404
        
    return jsonify({
        "placa": recibo["placa"],
        "horario_entrada": recibo["horario_entrada"],
        "horario_saida": recibo["horario_saida"],
        "valor_pago": recibo["valor_pago"]
    })

if __name__ == '__main__':
    from database import init_db
    from mqtt_listener import run_in_background
    
    # Garante que as tabelas existem antes de rodar
    init_db()
    
    # Inicia a escuta do MQTT em background
    print("Iniciando cliente MQTT...")
    run_in_background()
    
    # No Mac, o OpenCV precisa rodar na thread principal para abrir janelas
    # Por isso o threaded=False é necessário.
    app.run(host='0.0.0.0', port=3000, debug=False, threaded=False)
