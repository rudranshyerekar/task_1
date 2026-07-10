import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

// Define the core API service using an auto-generated Redux slice
export const crmApi = createApi({
  reducerPath: 'crmApi',
  baseQuery: fetchBaseQuery({ 
    baseUrl: 'http://localhost:8000/api/',
    // Standard auth insertion logic typically goes here via prepareHeaders
  }),
  tagTypes: ['Interaction', 'HCP', 'Product'],
  endpoints: (builder) => ({
    // ---- HCP Endpoints ----
    getHCPs: builder.query({
      query: (search) => search ? `hcps?search=${encodeURIComponent(search)}` : 'hcps',
      providesTags: ['HCP'],
    }),
    getHCP: builder.query({
      query: (id) => `hcps/${id}`,
      providesTags: (result, error, id) => [{ type: 'HCP', id }],
    }),

    // ---- Product Endpoints ----
    getProducts: builder.query({
      query: () => 'products',
      providesTags: ['Product'],
    }),

    // ---- Interaction Endpoints ----
    getInteractions: builder.query({
      query: ({ page = 1, pageSize = 20 } = {}) => `interactions?page=${page}&page_size=${pageSize}`,
      providesTags: (result) =>
        result
          ? [
              ...result.map(({ id }) => ({ type: 'Interaction', id })),
              { type: 'Interaction', id: 'LIST' },
            ]
          : [{ type: 'Interaction', id: 'LIST' }],
    }),
    
    getInteraction: builder.query({
      query: (id) => `interactions/${id}`,
      providesTags: (result, error, id) => [{ type: 'Interaction', id }],
    }),

    createInteraction: builder.mutation({
      query: (interactionData) => ({
        url: 'interactions',
        method: 'POST',
        body: interactionData,
      }),
      // Invalidate the interactions list to trigger a refetch
      invalidatesTags: [{ type: 'Interaction', id: 'LIST' }],
    }),

    updateInteraction: builder.mutation({
      query: ({ id, ...patch }) => ({
        url: `interactions/${id}`,
        method: 'PATCH',
        body: patch,
      }),
      invalidatesTags: (result, error, { id }) => [
        { type: 'Interaction', id },
        { type: 'Interaction', id: 'LIST' }, // Invalidate list because order/data changed
      ],
    }),
    
    // ---- Agent (AI) Endpoints ----
    chatWithAgent: builder.mutation({
       query: (chatRequest) => ({
           url: 'agent/chat',
           method: 'POST',
           body: chatRequest,
       }),
    }),

    // ---- Insights Endpoints (new, additive) ----
    getHcpInteractions: builder.query({
      query: (hcpId) => `hcps/${hcpId}/interactions`,
      providesTags: (result, error, hcpId) => [{ type: 'HCP', id: hcpId }],
    }),
    summarizeInteraction: builder.mutation({
      query: (interactionId) => ({
        url: `interactions/${interactionId}/summarize`,
        method: 'POST',
        body: {},
      }),
    }),
    getInteractionInsights: builder.query({
      query: (interactionId) => `interactions/${interactionId}/insights`,
    }),
    updateFollowupStatus: builder.mutation({
      query: ({ interactionId, index, status }) => ({
        url: `interactions/${interactionId}/followups`,
        method: 'PATCH',
        body: { index, status },
      }),
      invalidatesTags: (result, error, { interactionId }) => [
        { type: 'Interaction', id: interactionId },
      ],
    }),
  }),
});

// Export auto-generated hooks for functional components
export const {
  useGetHCPsQuery,
  useLazyGetHCPsQuery,
  useGetHCPQuery,
  useGetProductsQuery,
  useGetInteractionsQuery,
  useGetInteractionQuery,
  useCreateInteractionMutation,
  useUpdateInteractionMutation,
  useChatWithAgentMutation,
  useGetHcpInteractionsQuery,
  useSummarizeInteractionMutation,
  useGetInteractionInsightsQuery,
  useUpdateFollowupStatusMutation,
} = crmApi;
