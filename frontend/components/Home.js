import React from 'react';
import { Text, View, StyleSheet, SafeAreaView, TouchableOpacity, StatusBar, Platform } from 'react-native';
import { WebView } from 'react-native-webview';

export default function Home({ onNavigate }) {
  
  // URL ajustada exatamente para a Univap - Urbanova (São José dos Campos)
  const mapaUrl = 'https://maps.google.com/maps?q=Universidade+do+Vale+do+Para%C3%ADba,+Av.+Shishima+Hifumi,+2911+-+Urbanova,+S%C3%A3o+Jos%C3%A9+dos+Campos+-+SP&t=&z=16&ie=UTF8&iwloc=&output=embed';

  const renderizarMapa = () => {
    if (Platform.OS === 'web') {
      return React.createElement('iframe', {
        src: mapaUrl,
        style: { width: '100%', height: '100%', border: 'none' },
        allowFullScreen: true,
      });
    } else {
      const htmlMap = `
        <!DOCTYPE html>
        <html>
          <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
            <style>
              body { margin: 0; padding: 0; overflow: hidden; background-color: #1E293B; }
              iframe { width: 100vw; height: 100vh; border: none; }
            </style>
          </head>
          <body>
            <iframe src="${mapaUrl}" allowfullscreen></iframe>
          </body>
        </html>
      `;

      return (
        <WebView 
          source={{ html: htmlMap }} 
          style={{ flex: 1, backgroundColor: 'transparent' }} 
          javaScriptEnabled={true}
          domStorageEnabled={true}
          scrollEnabled={false} 
          originWhitelist={['*']}
        />
      );
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" />
      
      <View style={styles.content}>
        {/* Badge superior */}
        <View style={styles.badge}>
          <Text style={styles.badgeText}>PROJETO ENG COMP  • II</Text>
        </View>

        {/* Título Estilo Startup */}
        <Text style={styles.titulo}>
          SmartParking<Text style={styles.pontoVerde}>.</Text>
        </Text>
        
        <Text style={styles.descricao}>
          Gestão de estacionamentos inteligente. Monitoramento em tempo real operando com sensores ultrassônicos.
        </Text>

        {/* Mapa Interativo e Navegável na Univap */}
        <View style={styles.mapaContainer}>
          {renderizarMapa()}
          
          <View style={styles.mapaLabelContainer}>
            <Text style={styles.mapaLabel}>📍 Campus FEAU - Univap</Text>
          </View>
        </View>

        {/* Botão de Ação */}
        <TouchableOpacity style={styles.botaoPrincipal} onPress={onNavigate}>
          <Text style={styles.textoBotao}>Vagas Disponíveis →</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0B0F19', 
  },
  content: {
    flex: 1,
    padding: 24,
    justifyContent: 'center',
  },
  badge: {
    backgroundColor: 'rgba(46, 204, 113, 0.15)',
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
    marginBottom: 20,
    borderWidth: 1,
    borderColor: 'rgba(46, 204, 113, 0.3)',
  },
  badgeText: {
    color: '#2ecc71',
    fontSize: 12,
    fontWeight: 'bold',
    letterSpacing: 1,
  },
  titulo: {
    fontSize: 48,
    fontWeight: '900',
    color: '#FFFFFF',
    marginBottom: 15,
    letterSpacing: -1,
  },
  pontoVerde: {
    color: '#2ecc71',
  },
  descricao: {
    fontSize: 16,
    color: '#8A9AAC',
    lineHeight: 24,
    marginBottom: 30,
  },
  mapaContainer: {
    width: '100%',
    height: 240, 
    borderRadius: 16,
    overflow: 'hidden', 
    marginBottom: 40,
    borderWidth: 2,
    borderColor: '#1E293B',
    backgroundColor: '#1E293B',
  },
  mapaLabelContainer: {
    position: 'absolute',
    bottom: 15,
    left: 15,
    backgroundColor: 'rgba(0,0,0,0.8)',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 8,
    pointerEvents: 'none', 
  },
  mapaLabel: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 14,
  },
  botaoPrincipal: {
    backgroundColor: '#2ecc71', 
    paddingVertical: 18,
    borderRadius: 12,
    alignItems: 'center',
    shadowColor: '#2ecc71',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.4,
    shadowRadius: 10,
    elevation: 8,
  },
  textoBotao: {
    color: '#0B0F19', 
    fontSize: 18,
    fontWeight: '900',
    letterSpacing: 0.5,
  },
});