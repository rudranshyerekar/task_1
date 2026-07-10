import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Send, Bot, RefreshCcw } from 'lucide-react';
import { 
  addUserMessage, 
  addAgentMessage, 
  setLoading, 
  resetChat 
} from '../../store/chatSlice';
import { setDraft } from '../../store/interactionDraftSlice';
import { useChatWithAgentMutation } from '../../store/api';
import './ChatInterface.css';

export const ChatInterface = () => {
  const dispatch = useDispatch();
  const { sessionId, messages, isLoading } = useSelector(state => state.chat);
  const [inputText, setInputText] = useState('');
  const messagesEndRef = useRef(null);

  const [chatWithAgentMutation] = useChatWithAgentMutation();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async (e) => {
    e?.preventDefault();
    if (!inputText.trim() || isLoading) return;

    const userMessage = inputText.trim();
    setInputText('');
    dispatch(addUserMessage(userMessage));
    dispatch(setLoading(true));

    try {
      const response = await chatWithAgentMutation({
        session_id: sessionId,
        message: userMessage
      }).unwrap();

      // Dispatch the text reply to the chat interface
      dispatch(addAgentMessage(response.reply || "I encountered an error."));

      // Update the underlying structured form draft in-memory
      if (response.draft_interaction) {
          dispatch(setDraft(response.draft_interaction));
      }
      
    } catch (err) {
      console.error('Chat error:', err);
      dispatch(addAgentMessage("Sorry, I'm having trouble connecting to the server."));
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleReset = () => {
    if (window.confirm("Are you sure you want to clear the conversation and draft?")) {
      dispatch(resetChat());
      // Also clear the draft except for mode
      dispatch(setDraft({
          hcp_id: '',
          hcp_name: '',
          interaction_type: 'visit',
          interaction_date: new Date().toISOString().split('T')[0],
          interaction_time: '',
          products_discussed: [],
          samples_distributed: [],
          materials_shared: [],
          hcp_sentiment: '',
          key_discussion_points: '',
          follow_up_actions: [],
      }));
    }
  };

  return (
    <div className="chat-container animate-fade-in">
      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-bubble-wrapper ${msg.role}`}>
            {msg.role === 'agent' && (
              <div className="chat-avatar">
                <Bot size={16} color="var(--accent-primary)" />
              </div>
            )}
            <div className="chat-bubble">
              {msg.content}
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="typing-indicator">
            <div className="typing-dot"></div>
            <div className="typing-dot"></div>
            <div className="typing-dot"></div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      
      <form className="chat-input-container" onSubmit={handleSend}>
        <button type="button" className="chat-send-btn" onClick={handleReset} style={{ backgroundColor: 'transparent', boxShadow: 'none', color: 'var(--text-secondary)' }} title="Reset Chat">
          <RefreshCcw size={18} />
        </button>
        <input 
          type="text" 
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="e.g. Log a visit with Dr. Sharma about Cardivex..."
          className="chat-input"
          autoFocus
          disabled={isLoading}
        />
        <button 
          type="submit" 
          className="chat-send-btn" 
          disabled={!inputText.trim() || isLoading}
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  );
};
