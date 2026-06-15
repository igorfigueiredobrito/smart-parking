# Smart Parking v2 🚗💨

Um sistema completo de estacionamento inteligente contendo um Aplicativo Mobile (React Native / Expo), uma API Backend (Python / Flask / SQLite) e integração em tempo real com hardware (via MQTT / HiveMQ).

---

## 🏗 Arquitetura do Projeto

O projeto está dividido em três principais pilares:
1. **Frontend**: App móvel em React Native (Expo) que exibe as vagas em tempo real.
2. **Backend**: API RESTful em Python (Flask) que gerencia os pagamentos, horários de entrada/saída e banco de dados SQLite, além de um Listener MQTT em background.
3. **Hardware**: Dispositivo(s) embarcado(s) (ex: ESP8266/ESP32) enviando o status dos sensores para a nuvem.

---

## 🔌 1. Integração MQTT (HiveMQ Cloud)

O hardware comunica com o Backend em tempo real através do broker MQTT.

**Dados de Conexão do Broker (HiveMQ):**
- **URL (Host):** `8655145d1d114333aa5b164785b4bea1.s1.eu.hivemq.cloud`
- **Porta:** `8883` (Com suporte a TLS/SSL)
- **Usuário:** `esp8266_estacionamento`
- **Senha:** `Teste123`

**Comunicação (Publish):**
O ESP deve publicar mensagens simples (`0` para vaga livre e `1` para vaga ocupada) nos respectivos tópicos de cada vaga:
- **Vaga 01:** `estacionamento/vaga1`
- **Vaga 02:** `estacionamento/vaga2`

---

## 🐍 2. Backend (Python + Flask)

O Backend serve tanto as requisições HTTP do aplicativo móvel, quanto escuta 24 horas as mensagens MQTT vindas do Hardware.

### Pré-requisitos
- Python 3.x
- O arquivo `database.db` será criado automaticamente.

### Como rodar o Backend:
Abra o terminal na pasta raiz do projeto e execute:
```bash
# Entre na pasta do backend
cd backend

# Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate  # Mac/Linux
# (No Windows use: venv\Scripts\activate)

# Instale as dependências
pip install -r requirements.txt

# Inicie a aplicação (API + MQTT Listener)
python app.py
```
> O servidor iniciará na porta `3000` do seu localhost e começará a escutar os eventos do HiveMQ em segundo plano.

---

## 📱 3. Frontend (React Native / Expo)

Aplicativo que lê os dados do Backend a cada 3 segundos, mantendo a visão do usuário em sincronia com o hardware físico.

### Pré-requisitos
- Node.js instalado
- App "Expo Go" instalado no seu celular iOS ou Android.

### Como configurar o IP:
Se houver problemas de conexão (erro de *Network request timed out*), você precisará garantir que o app está apontando para o IP correto do computador que está rodando o Backend na sua rede Wi-Fi.
- Abra `frontend/components/vagas.js`.
- Edite o campo `BACKEND_URL` com o IP atual do seu computador na rede local (ex: `192.168.0.x`).

### Como rodar o App:
Abra outro terminal na pasta raiz do projeto e execute:
```bash
# Entre na pasta do frontend
cd frontend

# Instale os pacotes necessários (só precisa na 1ª vez)
npm install

# Inicie o Expo
npm start
```
Escaneie o QR Code exibido no terminal com a câmera do seu celular para abrir a versão de desenvolvimento do app.

---

## 💡 Fluxo de Execução
1. Um carro estaciona na Vaga 01.
2. O ESP publica `1` no tópico `estacionamento/vaga1` no HiveMQ.
3. O `mqtt_listener.py` que está rodando junto ao `app.py` recebe o `1`.
4. O Listener converte e envia um POST para a própria API do Flask atualizando o banco de dados e gravando o horário de entrada.
5. O aplicativo React Native, no próximo "tick" de 3 segundos, lê o banco e fica vermelho mostrando a vaga ocupada.
6. O carro sai, o ESP publica `0`.
7. O fluxo se repete, o banco de dados calcula o tempo gasto x preço.
8. O aplicativo mostra um *Toast* (notificação) de pagamento recebido exibindo os horários e o valor cobrado.
