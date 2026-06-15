import paho.mqtt.client as mqtt
import requests
import json
import threading

# Configurações do HiveMQ
MQTT_BROKER = "8655145d1d114333aa5b164785b4bea1.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_USER = "esp8266_estacionamento"
MQTT_PASSWORD = "Teste123"
MQTT_TOPIC = "estacionamento/#"

# URL da nossa própria API local
API_URL = "http://127.0.0.1:3000/api/vagas"

def map_topic_to_id(topic):
    # Converte 'estacionamento/vaga1' para 'VAGA 01'
    parts = topic.split('/')
    if len(parts) >= 2:
        vaga_str = parts[-1]
        if vaga_str.startswith("vaga"):
            num = vaga_str.replace("vaga", "")
            return f"VAGA {num.zfill(2)}"
    return None

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Conectado ao HiveMQ com sucesso!")
        client.subscribe(MQTT_TOPIC)
        print(f"[MQTT] Inscrito no tópico: {MQTT_TOPIC}")
    else:
        print(f"[MQTT] Falha ao conectar. Código: {rc}")

def on_message(client, userdata, msg):
    try:
        topic = msg.topic
        payload = msg.payload.decode('utf-8').strip()
        print(f"\n[MQTT] Mensagem recebida no tópico {topic}: {payload}")
        
        vaga_id = map_topic_to_id(topic)
        if not vaga_id:
            print(f"[MQTT] Tópico ignorado ou não reconhecido: {topic}")
            return
            
        # Payload 0 = Livre (disponivel: True), Payload 1 = Ocupado (disponivel: False)
        disponivel = None
        if payload == "0":
            disponivel = True
        elif payload == "1":
            disponivel = False
        else:
            print(f"[MQTT] Payload desconhecido ignorado: {payload}")
            return
            
        # Chama a nossa API local para atualizar a vaga
        data = {
            "disponivel": disponivel,
            "placa": "HARDWARE SENSOR"
        }
        
        response = requests.post(f"{API_URL}/{vaga_id}", json=data)
        if response.status_code == 200:
            print(f"[MQTT] Vaga {vaga_id} atualizada com sucesso via API!")
        else:
            print(f"[MQTT] Erro ao atualizar API: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"[MQTT] Erro ao processar mensagem: {e}")

def start_mqtt_listener():
    client = mqtt.Client()
    
    # Configuração TLS obrigatória para porta 8883 no HiveMQ Cloud
    client.tls_set(tls_version=mqtt.ssl.PROTOCOL_TLS)
    
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        # Inicia o loop em uma thread nativa do paho-mqtt
        client.loop_start()
    except Exception as e:
        print(f"[MQTT] Erro fatal de conexão: {e}")

# Função para iniciar via thread do app.py
def run_in_background():
    thread = threading.Thread(target=start_mqtt_listener, daemon=True)
    thread.start()

if __name__ == "__main__":
    # Permite rodar o script isoladamente para testes
    start_mqtt_listener()
    import time
    while True:
        time.sleep(1)
