import urllib.request
import json
import urllib.error
import tkinter as tk
from tkinter import messagebox

BASE_URL = "http://localhost:3000/api/vagas"

def send_request(vaga_id, disponivel, placa="DESCONHECIDA"):
    url_formatada = vaga_id.replace(' ', '%20')
    url = f"{BASE_URL}/{url_formatada}"
    
    dados = json.dumps({"disponivel": disponivel, "placa": placa}).encode('utf-8')
    req = urllib.request.Request(url, data=dados, headers={'Content-Type': 'application/json'}, method='POST')
    
    try:
        with urllib.request.urlopen(req) as response:
            res_body = response.read()
            parsed = json.loads(res_body)
            return True, parsed
    except urllib.error.URLError as e:
        return False, str(e)

def ocupar_vaga(vaga_id, entry_placa):
    placa = entry_placa.get().strip().upper()
    
    # Validação obrigatória da placa antes de entrar na vaga
    if not placa:
        messagebox.showwarning("Placa Obrigatória", "Por favor, digite a placa do veículo antes de tentar estacionar!")
        return
        
    sucesso, resposta = send_request(vaga_id, False, placa)
    if sucesso:
        msg = f"Resposta do Servidor:\n{resposta.get('message', '')}"
        messagebox.showinfo("Carro Estacionado", msg)
        # Limpa o campo da placa para o próximo carro
        entry_placa.delete(0, tk.END)
    else:
        messagebox.showerror("Erro de Conexão", f"Erro ao conectar com servidor:\n{resposta}")

def liberar_vaga(vaga_id):
    # Para sair, não precisa validar placa, apenas mandar a liberação
    sucesso, resposta = send_request(vaga_id, True)
    if sucesso:
        msg = f"Resposta do Servidor:\n{resposta.get('message', '')}\n\n"
        if 'valor_pago' in resposta:
            msg += f"Placa do veículo: {resposta.get('placa', '')}\n"
            msg += f"Valor da Tarifa: R$ {resposta['valor_pago']:.2f}\n"
        messagebox.showinfo("Vaga Liberada", msg)
    else:
        messagebox.showerror("Erro de Conexão", f"Erro ao conectar com servidor:\n{resposta}")

def main():
    # Cria a janela principal
    root = tk.Tk()
    root.title("Simulador Smart Parking (Painel)")
    root.geometry("450x380")
    
    # Tenta centralizar a janela no Mac
    try:
        root.eval('tk::PlaceWindow . center')
    except:
        pass
    
    lbl_titulo = tk.Label(root, text="Controle de Cancelas", font=("Helvetica", 18, "bold"))
    lbl_titulo.pack(pady=15)
    
    # Frame para a Placa
    frame_placa = tk.Frame(root, pady=10)
    frame_placa.pack()
    
    lbl_placa = tk.Label(frame_placa, text="1. Digite a Placa do Veículo:", font=("Helvetica", 12))
    lbl_placa.pack()
    
    entry_placa = tk.Entry(frame_placa, font=("Helvetica", 18), justify="center", width=12)
    entry_placa.pack(pady=5)
    
    # Frame para as Vagas
    frame_vagas = tk.Frame(root, pady=10)
    frame_vagas.pack()
    
    lbl_vagas = tk.Label(frame_vagas, text="2. Selecione a Vaga:", font=("Helvetica", 12))
    lbl_vagas.grid(row=0, column=0, columnspan=2, pady=10)
    
    # Vaga 01
    lbl_v1 = tk.Label(frame_vagas, text="VAGA 01", font=("Helvetica", 11, "bold"))
    lbl_v1.grid(row=1, column=0, columnspan=2)
    
    btn_ocupar_v1 = tk.Button(frame_vagas, text="🔴 Entrada", width=12, height=2,
                              command=lambda: ocupar_vaga("VAGA 01", entry_placa))
    btn_ocupar_v1.grid(row=2, column=0, padx=5, pady=2)
    
    btn_liberar_v1 = tk.Button(frame_vagas, text="🟢 Saída", width=12, height=2,
                               command=lambda: liberar_vaga("VAGA 01"))
    btn_liberar_v1.grid(row=2, column=1, padx=5, pady=2)
    
    # Espaçamento
    tk.Label(frame_vagas, text="").grid(row=3, column=0, pady=5)
    
    # Vaga 02
    lbl_v2 = tk.Label(frame_vagas, text="VAGA 02", font=("Helvetica", 11, "bold"))
    lbl_v2.grid(row=4, column=0, columnspan=2)
    
    btn_ocupar_v2 = tk.Button(frame_vagas, text="🔴 Entrada", width=12, height=2,
                              command=lambda: ocupar_vaga("VAGA 02", entry_placa))
    btn_ocupar_v2.grid(row=5, column=0, padx=5, pady=2)
    
    btn_liberar_v2 = tk.Button(frame_vagas, text="🟢 Saída", width=12, height=2,
                               command=lambda: liberar_vaga("VAGA 02"))
    btn_liberar_v2.grid(row=5, column=1, padx=5, pady=2)
    
    # Loop da interface gráfica
    root.mainloop()

if __name__ == "__main__":
    main()
