import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { ShieldCheck, Sparkles } from 'lucide-react';
import 'katex/dist/katex.min.css';

const MessageList = ({ messages, loading, chatEndRef }) => {
  if (messages.length === 0) {
    return (
      <div style={{ textAlign: 'center', color: '#94a3b8', margin: 'auto' }}>
        <div style={{ background: '#e0e7ff', padding: '20px', borderRadius: '50%', color: 'var(--primary)', width: 'fit-content', margin: '0 auto 1rem auto' }}>
          <Sparkles size={40} />
        </div>
        <h3>Ready to Solve</h3>
        <p style={{ fontSize: '0.9rem' }}>Enter a problem to generate a Knowledge Graph.</p>
      </div>
    );
  }

  return (
    <div className="chat-history">
      {messages.map((msg, idx) => (
        <div key={idx} className={`message ${msg.role} animate-fade-in`}>
          <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
            {msg.content}
          </ReactMarkdown>
          {msg.verification && (
            <div style={{ marginTop: '10px', padding: '10px', background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '8px', color: '#15803d', fontSize: '0.9rem', display: 'flex', gap: '8px' }}>
              <ShieldCheck size={16} style={{ flexShrink: 0 }} />
              <div><strong>Verified:</strong> {msg.verification}</div>
            </div>
          )}
        </div>
      ))}
      {loading && <div className="message ai animate-fade-in" style={{ color: '#64748b' }}>Thinking...</div>}
      <div ref={chatEndRef} />
    </div>
  );
};

export default MessageList;