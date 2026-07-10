import { createSlice } from '@reduxjs/toolkit';
import { v4 as uuidv4 } from 'uuid';

const initialState = {
  sessionId: uuidv4(),
  messages: [
    { role: 'agent', content: 'Hi! I am your AI CRM assistant. How can I help you log your interaction today?' }
  ],
  isLoading: false,
};

export const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload });
    },
    addAgentMessage: (state, action) => {
      state.messages.push({ role: 'agent', content: action.payload });
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    resetChat: (state) => {
      state.sessionId = uuidv4();
      state.messages = [
        { role: 'agent', content: 'Chat reset. How can I help you today?' }
      ];
      state.isLoading = false;
    }
  }
});

export const { addUserMessage, addAgentMessage, setLoading, resetChat } = chatSlice.actions;
export default chatSlice.reducer;
