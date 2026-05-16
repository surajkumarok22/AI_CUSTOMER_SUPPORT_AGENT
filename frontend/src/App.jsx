import { useState, useRef, useEffect } from 'react';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputQuery, setInputQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputQuery.trim()) return;

    const userMessage = { role: 'user', content: inputQuery };
    const currentHistory = [...messages];
    
    setMessages([...currentHistory, userMessage]);
    setInputQuery('');
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: userMessage.content,
          history: currentHistory.slice(-6)
        }),
      });

      if (!response.ok) {
        throw new Error('Network response was not ok');
      }

      const data = await response.json();
      
      const aiMessage = { 
        role: 'assistant', 
        content: data.answer,
        sources: data.sources 
      };
      
      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error fetching chat response:', error);
      const errorMessage = { 
        role: 'assistant', 
        content: 'Sorry, there was an error processing your request. Please check your connection and try again.'
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>AI Agent</h2>
        </div>
        <div className="sidebar-content">
          <p className="sidebar-description">
            Welcome to the intelligent Customer Support Agent. Ask questions about our services and policies.
          </p>
          <div className="recent-sources">
            {messages.length > 0 && messages[messages.length - 1].sources && messages[messages.length - 1].sources.length > 0 && (
              <div className="sources-container">
                <h3>Sources used for last answer:</h3>
                <ul>
                  {messages[messages.length - 1].sources.map((source, idx) => (
                    <li key={idx}>{source}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
        <div className="sidebar-footer">
          <button className="new-chat-btn" onClick={() => setMessages([])}>
            + New Conversation
          </button>
        </div>
      </aside>

      <main className="chat-main">
        <header className="chat-header">
          <h1>Customer Support</h1>
          <span className="status-indicator">
            <span className="dot"></span> Online
          </span>
        </header>

        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">👋</div>
              <h2>How can I help you today?</h2>
              <p>Type your question below to get started.</p>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((msg, index) => (
                <div key={index} className={`message-wrapper ${msg.role}`}>
                  <div className="message-bubble">
                    <div className="message-content">{msg.content}</div>
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="message-wrapper assistant">
                  <div className="message-bubble loading">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <div className="input-container">
          <form onSubmit={handleSendMessage} className="input-form">
            <input
              type="text"
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              placeholder="Type your message..."
              disabled={isLoading}
              autoFocus
            />
            <button 
              type="submit" 
              disabled={isLoading || !inputQuery.trim()}
              className="send-button"
            >
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
                <path d="M3.478 2.404a.75.75 0 00-.926.941l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.404z" />
              </svg>
            </button>
          </form>
          <div className="disclaimer">
            AI can make mistakes. Verify important information.
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
