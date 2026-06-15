import React, { useState, useEffect, useRef } from 'react';
import { Text, View, StyleSheet, SafeAreaView, TouchableOpacity } from 'react-native';
import Toast from 'react-native-toast-message';

export default function Vagas({ onNavigate }) {
  const [vagas, setVagas] = useState([
    { id: 'VAGA 01', disponivel: true },
    { id: 'VAGA 02', disponivel: true },
  ]);
  
  // Guardamos o estado anterior para comparar se houve mudança (carro saiu)
  const vagasRef = useRef(vagas);

  // ATENÇÃO: O IP abaixo foi atualizado automaticamente para o endereço do seu Mac na rede.
  const BACKEND_URL = 'http://172.17.27.141:3000/api/vagas';
  const RECIBO_URL = 'http://172.17.27.141:3000/api/recibo/';

  useEffect(() => {
    const buscarVagas = async () => {
      try {
        const response = await fetch(BACKEND_URL);
        const data = await response.json();
        
        // Compara com as vagas antigas para ver se alguma vaga "ocupada" virou "livre"
        data.forEach(vagaAtual => {
          const vagaAntiga = vagasRef.current.find(v => v.id === vagaAtual.id);
          
          if (vagaAntiga && !vagaAntiga.disponivel && vagaAtual.disponivel) {
            // Um carro acabou de sair! Vamos buscar o recibo dele.
            fetch(`${RECIBO_URL}${encodeURIComponent(vagaAtual.id)}`)
              .then(res => res.json())
              .then(recibo => {
                if (recibo.valor_pago !== undefined) {
                  // Formata as datas (pega só a hora "HH:MM")
                  const tEntrada = new Date(recibo.horario_entrada.replace(" ", "T")).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
                  const tSaida = new Date(recibo.horario_saida.replace(" ", "T")).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
                  
                  // Dispara a notificação ESTILO KIWIFY
                  Toast.show({
                    type: 'success',
                    text1: `💰 Pagamento Recebido! R$ ${recibo.valor_pago.toFixed(2)}`,
                    text2: `🚗 Placa: ${recibo.placa} | ⏱ Duração: ${tEntrada} às ${tSaida}`,
                    visibilityTime: 6000,
                    position: 'top',
                    topOffset: 60,
                  });
                }
              })
              .catch(err => console.error("Erro ao buscar recibo:", err));
          }
        });
        
        vagasRef.current = data; // Atualiza a referência para a próxima rodada
        setVagas(data);
      } catch (error) {
        console.error("Erro ao buscar vagas:", error);
      }
    };

    buscarVagas();
    const intervalo = setInterval(buscarVagas, 3000);

    return () => clearInterval(intervalo);
  }, []);

  const vagasLivres = vagas.filter((vaga) => vaga.disponivel).length;
  const totalVagas = vagas.length;

  return (
    <SafeAreaView style={styles.container}>
      
      {/* Botão de Voltar Minimalista */}
      <TouchableOpacity style={styles.botaoVoltar} onPress={onNavigate}>
        <Text style={styles.textoVoltar}>← Overview</Text>
      </TouchableOpacity>

      <View style={styles.content}>
        
        {/* Painel Central */}
        <View style={styles.painel}>
          <Text style={styles.painelTitulo}>Vagas Livres</Text>
          <Text style={[styles.painelNumero, vagasLivres === 0 && styles.textoVermelho]}>
            {vagasLivres} <Text style={styles.painelTotal}>/ {totalVagas}</Text>
          </Text>
        </View>

        {/* Mapa das Vagas Lado a Lado */}
        <View style={styles.mapaContainer}>
          <Text style={styles.mapaTitulo}>Status em Tempo Real</Text>
          
          <View style={styles.estacionamento}>
            {vagas.map((vaga) => (
              <View
                key={vaga.id}
                style={[
                  styles.vaga,
                  vaga.disponivel ? styles.vagaLivre : styles.vagaOcupada,
                ]}
              >
                {/* Container rotacionado corrige o bug do iOS */}
                <View style={styles.rotacaoContainer}>
                  <Text style={styles.vagaTexto}>{vaga.id}</Text>
                </View>
                
                <Text style={styles.statusTexto}>
                  {vaga.disponivel ? 'LIVRE' : 'OCUPADA'}
                </Text>
              </View>
            ))}
          </View>
        </View>
      </View>

    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0B0F19',
  },
  botaoVoltar: {
    padding: 20,
    marginTop: 10,
  },
  textoVoltar: {
    color: '#8A9AAC',
    fontSize: 16,
    fontWeight: '600',
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    alignItems: 'center',
  },
  painel: {
    backgroundColor: '#151C2C', 
    width: '100%',
    padding: 30,
    borderRadius: 20,
    alignItems: 'center',
    marginBottom: 50,
    borderWidth: 1,
    borderColor: '#1E293B',
  },
  painelTitulo: {
    fontSize: 16,
    color: '#8A9AAC',
    fontWeight: '700',
    textTransform: 'uppercase',
    letterSpacing: 1,
  },
  painelNumero: {
    fontSize: 72,
    fontWeight: '900',
    color: '#2ecc71',
    marginTop: 5,
  },
  textoVermelho: {
    color: '#e74c3c',
  },
  painelTotal: {
    fontSize: 32,
    color: '#334155',
  },
  mapaContainer: {
    width: '100%',
    alignItems: 'center',
  },
  mapaTitulo: {
    fontSize: 14,
    fontWeight: '700',
    color: '#8A9AAC',
    marginBottom: 20,
    textTransform: 'uppercase',
    letterSpacing: 1,
  },
  estacionamento: {
    flexDirection: 'row',
    justifyContent: 'center',
    width: '100%',
    gap: 20,
  },
  vaga: {
    width: 130,
    height: 220,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 2,
    borderColor: 'rgba(255,255,255,0.1)',
  },
  vagaLivre: {
    backgroundColor: 'rgba(46, 204, 113, 0.15)',
    borderColor: '#2ecc71',
  },
  vagaOcupada: {
    backgroundColor: 'rgba(231, 76, 60, 0.15)',
    borderColor: '#e74c3c',
  },
  rotacaoContainer: {
    transform: [{ rotate: '-90deg' }],
    width: 160, // Força um espaço horizontal antes de girar para evitar a quebra no iOS
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 20, 
  },
  vagaTexto: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 24,
  },
  statusTexto: {
    position: 'absolute',
    bottom: 15,
    color: '#FFFFFF',
    fontSize: 12,
    fontWeight: 'bold',
    opacity: 0.8,
  }
});