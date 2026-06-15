import React, { useState } from 'react';
import Toast from 'react-native-toast-message';
import Home from './components/Home';
import Vagas from './components/vagas';

export default function App() {
  const [telaAtual, setTelaAtual] = useState('home');

  return (
    <>
      {telaAtual === 'home' ? (
        <Home onNavigate={() => setTelaAtual('vagas')} />
      ) : (
        <Vagas onNavigate={() => setTelaAtual('home')} />
      )}
      <Toast />
    </>
  );
}