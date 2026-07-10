import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  hcp_id: '',
  hcp_name: '',
  interaction_type: 'visit', // default
  interaction_date: new Date().toISOString().split('T')[0],
  interaction_time: '',
  products_discussed: [], // array of objects {id, name}
  samples_distributed: [],
  materials_shared: [],
  hcp_sentiment: '',
  key_discussion_points: '',
  follow_up_actions: [],
  raw_input_mode: 'form', // default
  raw_transcript: '',
};

export const interactionDraftSlice = createSlice({
  name: 'interactionDraft',
  initialState,
  reducers: {
    setField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },
    setDraft: (state, action) => {
      // Used by the agent to bulk-update the form
      return { ...state, ...action.payload };
    },
    resetDraft: (state) => {
      // Keep the current raw_input_mode
      const mode = state.raw_input_mode;
      return { ...initialState, raw_input_mode: mode };
    },
    toggleMode: (state) => {
      state.raw_input_mode = state.raw_input_mode === 'form' ? 'chat' : 'form';
    }
  },
});

export const { setField, setDraft, resetDraft, toggleMode } = interactionDraftSlice.actions;
export default interactionDraftSlice.reducer;
