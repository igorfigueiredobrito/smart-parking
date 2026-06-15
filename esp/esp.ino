// Projeto Final: Estacionamento IoT Completo (Sensores, LEDs, Cancela e MQTT Seguro)
// Placa: ESP8266 (NodeMCU)

#include <ESP8266WiFi.h>
#include "PubSubClient.h"
#include <Servo.h>

// --- CONFIGURAÇÃO DO WI-FI ---
const char* ssid     = "UnivapWifi";
const char* password = "universidade";

// --- CONFIGURAÇÃO DO BROKER MQTT (HiveMQ Cloud) ---
const char* mqtt_server   = "8655145d1d114333aa5b164785b4bea1.s1.eu.hivemq.cloud";
const int   mqtt_port     = 8883; // Porta de conexão segura (TLS)
const char* mqtt_user     = "esp8266_estacionamento";
const char* mqtt_password = "Teste123";

// Criação dos clientes para conexão criptografada
WiFiClientSecure espClient; 
PubSubClient client(espClient);
Servo cancela;

// --- PINOS ---
#define TRIG_VAGA1   14 // D5 
#define ECHO_VAGA1   12 // D6 
#define LED_VERM_V1  16 // D0 
#define LED_VERDE_V1 5  // D1 

#define TRIG_VAGA2   13 // D7 
#define ECHO_VAGA2   15 // D8 
#define LED_VERM_V2  4  // D2 
#define LED_VERDE_V2 0  // D3 
#define PINO_SERVO   2  // D4

const int DISTANCIA_OCUPADA_V1 = 8; 
const int DISTANCIA_OCUPADA_V2 = 9; 

// --- VARIÁVEIS DE ESTADO (Para evitar flood de mensagens na nuvem) ---
bool statusAnteriorV1 = false; // false = livre, true = ocupada
bool statusAnteriorV2 = false;

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Conectando na rede Wi-Fi: ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  // Fica rodando os pontinhos até o roteador liberar o IP
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWi-Fi conectado com sucesso!");
  Serial.print("IP obtido: ");
  Serial.println(WiFi.localIP());

  // CONFIGURAÇÃO CRUCIAL: Ignora a validação do certificado SSL para não travar a memória do ESP8266
  espClient.setInsecure();
}

void reconnect() {
  // Loop até reconectar no servidor MQTT
  while (!client.connected()) {
    Serial.print("Tentando conexao com o HiveMQ Cloud...");
    
    // Gera um ID aleatório para a placa não dar conflito
    String clientId = "ESP8266Client-";
    clientId += String(random(0xffff), HEX);
    
    // Tenta conectar passando o Usuário e Senha criados
    if (client.connect(clientId.c_str(), mqtt_user, mqtt_password)) {
      Serial.println("Conectado ao Broker!");
    } else {
      Serial.print("Falhou, rc=");
      Serial.print(client.state());
      Serial.println(" Tentando novamente em 5 segundos...");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200); 
  delay(1000);
  
  pinMode(TRIG_VAGA1, OUTPUT); pinMode(ECHO_VAGA1, INPUT);
  pinMode(TRIG_VAGA2, OUTPUT); pinMode(ECHO_VAGA2, INPUT);
  pinMode(LED_VERM_V1, OUTPUT); pinMode(LED_VERDE_V1, OUTPUT);
  pinMode(LED_VERM_V2, OUTPUT); pinMode(LED_VERDE_V2, OUTPUT);

  cancela.attach(PINO_SERVO);
  cancela.write(0); 

  // Inicia Wi-Fi e configura o alvo do MQTT
  setup_wifi();
  client.setServer(mqtt_server, mqtt_port);
}

void loop() {
  // Mantém a conexão com a nuvem sempre viva
  if (!client.connected()) {
    reconnect();
  }
  client.loop(); 

  // Leituras dos sensores com respiro acústico
  int distVaga1 = lerDistancia(TRIG_VAGA1, ECHO_VAGA1);
  delay(50); 
  int distVaga2 = lerDistancia(TRIG_VAGA2, ECHO_VAGA2);

  bool vaga1Ocupada = false;
  bool vaga2Ocupada = false;

  // --- LÓGICA DA VAGA 01 ---
  if (distVaga1 > 0 && distVaga1 <= DISTANCIA_OCUPADA_V1) {
    digitalWrite(LED_VERDE_V1, LOW);  digitalWrite(LED_VERM_V1, HIGH);  
    vaga1Ocupada = true;
  } else {
    digitalWrite(LED_VERDE_V1, HIGH); digitalWrite(LED_VERM_V1, LOW);   
    vaga1Ocupada = false;
  }

  // --- LÓGICA DA VAGA 02 ---
  if (distVaga2 > 0 && distVaga2 <= DISTANCIA_OCUPADA_V2) {
    digitalWrite(LED_VERDE_V2, LOW);  digitalWrite(LED_VERM_V2, HIGH);  
    vaga2Ocupada = true;
  } else {
    digitalWrite(LED_VERDE_V2, HIGH); digitalWrite(LED_VERM_V2, LOW);   
    vaga2Ocupada = false;
  }

  // --- ENVIO DAS MENSAGENS MQTT (Só publica se mudar de estado) ---
  if (vaga1Ocupada != statusAnteriorV1) {
    statusAnteriorV1 = vaga1Ocupada;
    if (vaga1Ocupada) {
      client.publish("estacionamento/vaga1", "1"); // Tópico e Mensagem (1 = Ocupado)
      Serial.println("-> MQTT: Vaga 1 Ocupada (1) publicada!");
    } else {
      client.publish("estacionamento/vaga1", "0"); // Tópico e Mensagem (0 = Livre)
      Serial.println("-> MQTT: Vaga 1 Livre (0) publicada!");
    }
  }

  if (vaga2Ocupada != statusAnteriorV2) {
    statusAnteriorV2 = vaga2Ocupada;
    if (vaga2Ocupada) {
      client.publish("estacionamento/vaga2", "1");
      Serial.println("-> MQTT: Vaga 2 Ocupada (1) publicada!");
    } else {
      client.publish("estacionamento/vaga2", "0");
      Serial.println("-> MQTT: Vaga 2 Livre (0) publicada!");
    }
  }

  // --- LÓGICA DA CANCELA ---
  if (vaga1Ocupada && vaga2Ocupada) { cancela.write(90); } 
  else { cancela.write(0); }

  delay(500); 
}

// Função nativa do sensor
int lerDistancia(int pinoTrig, int pinoEcho) {
  digitalWrite(pinoTrig, LOW);  delayMicroseconds(2);
  digitalWrite(pinoTrig, HIGH); delayMicroseconds(10);
  digitalWrite(pinoTrig, LOW);
  long duracao = pulseIn(pinoEcho, HIGH, 30000);
  if (duracao == 0) return 0; 
  else return duracao * 0.034 / 2; 
}