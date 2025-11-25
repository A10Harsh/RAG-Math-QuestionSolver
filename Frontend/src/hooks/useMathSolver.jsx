import { useState, useRef, useEffect } from 'react';
import { processQuery, verifyManually } from '../services/apiService';

export const useMathSolver = () => {

  const [messages, setMessages] = useState([]);
  const [currentGraph, setCurrentGraph] = useState([]);
  const [currentGraphFile, setCurrentGraphFile] = useState(null);
  const [currentContext, setCurrentContext] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isOffline, setIsOffline] = useState(false);

  const chatEndRef = useRef(null);
  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const handleReset = () => {
    if(window.confirm("End session and clear data?")) {
      setMessages([]);
      setCurrentGraph([]);
      setCurrentGraphFile(null);
      setCurrentContext([]);
      setIsOffline(false);
    }
  };

  const handleSend = async (text, config) => {
    setLoading(true);
    const newHistory = [...messages, { role: 'user', content: text }];
    setMessages(newHistory);

    const mode = messages.length === 0 ? 'solve' : 'chat';
    
    const payload = {
      question: text,
      model: config.model,
      mode: mode,
      history: messages.map(m => ({ role: m.role, content: m.content })),
      verify: mode === 'solve' ? config.autoVerify : false,
      generate_graph: config.enableGraph
    };

    const result = await processQuery(payload);

    if (!result.success) setIsOffline(true);

    const data = result.data;
    
    setMessages(prev => [...prev, { 
      role: 'ai', 
      content: data.answer,
      verification: data.verification || null
    }]);

    if (mode === 'solve') {// solving mode
      setCurrentGraph(data.triplets || []);
      setCurrentContext(data.context || []);
      if (data.graph_file) setCurrentGraphFile(data.graph_file);
    }
    
    setLoading(false);
  };

  const handleManualVerify = async (model) => {
    if (messages.length < 2) return;
    setLoading(true);
    
    const lastAiMsg = messages[messages.length - 1];
    const lastUserMsg = messages[messages.length - 2];

    const payload = {
      mode: 'verify_only',
      question: lastUserMsg.content,
      answer_to_verify: lastAiMsg.content,
      model: model
    };

    const result = await verifyManually(payload);

    setMessages(prev => {
      const updated = [...prev];
      updated[updated.length - 1].verification = result.data.verification;
      return updated;
    });
    setLoading(false);
  };

  return {
    messages,
    loading,
    isOffline,
    currentGraph,
    currentGraphFile,
    currentContext,
    chatEndRef,
    actions: { handleSend, handleReset, handleManualVerify }
  };
};