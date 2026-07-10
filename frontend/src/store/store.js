import { configureStore } from '@reduxjs/toolkit';
import { crmApi } from './api';
import interactionDraftReducer from './interactionDraftSlice';
import chatReducer from './chatSlice';

export const store = configureStore({
  reducer: {
    // Add the generated reducer as a specific top-level slice
    [crmApi.reducerPath]: crmApi.reducer,
    interactionDraft: interactionDraftReducer,
    chat: chatReducer,
  },
  // Adding the api middleware enables caching, invalidation, polling,
  // and other useful features of `rtk-query`.
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(crmApi.middleware),
});
