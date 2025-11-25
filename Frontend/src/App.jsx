import React, { useState } from 'react';
import { useMathSolver } from './hooks/useMathSolver';
import Header from './components/Layout/Header';
import MessageList from './components/Chat/MessageList';
import InputArea from './components/Chat/InputArea';
import EvidencePanel from './components/Evidence/EvidencePanel';
import './styles/App.css'; 

function App() {
  const {
    messages,
    loading,
    isOffline,
    currentGraph,
    currentGraphFile,
    currentContext,
    chatEndRef,
    actions
  } = useMathSolver();

  // Local UI state for model selection (doesn't need complex logic hook)
  const [model, setModel] = useState('gpt-mini');

  const shouldShowVerify = messages.length > 0 && 
                           messages[messages.length - 1].role === 'ai' && 
                           !messages[messages.length - 1].verification;

  return (
    <div className="container">
      <Header isOffline={isOffline} onReset={actions.handleReset} />

      <div className="main-grid">
        
        <div className="panel">
          <MessageList 
            messages={messages} 
            loading={loading} 
            chatEndRef={chatEndRef} 
          />
          <InputArea 
            onSend={actions.handleSend}
            onVerify={() => actions.handleManualVerify(model)}
            loading={loading}
            showVerifyBtn={shouldShowVerify}
            model={model}
            setModel={setModel}
          />
        </div>


        <EvidencePanel 
          graphData={currentGraph}
          graphFile={currentGraphFile}
          contextData={currentContext}
        />
      </div>
    </div>
  );
}

export default App;