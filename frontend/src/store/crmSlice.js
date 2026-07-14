import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { interactionApi, hcpApi, productApi, chatApi } from '../api/apiClient';

// ─── Async Thunks ─────────────────────────────────────────────────────────────

export const fetchHCPs = createAsyncThunk('crm/fetchHCPs', async (search = '') => {
  const res = await hcpApi.getAll(search);
  return res.data;
});

export const fetchInteractions = createAsyncThunk('crm/fetchInteractions', async (hcpId = null) => {
  const res = await interactionApi.getAll(hcpId);
  return res.data;
});

export const fetchProducts = createAsyncThunk('crm/fetchProducts', async () => {
  const res = await productApi.getAll();
  return res.data;
});

export const createInteraction = createAsyncThunk('crm/createInteraction', async (data) => {
  const res = await interactionApi.create(data);
  return res.data;
});

export const updateInteraction = createAsyncThunk('crm/updateInteraction', async ({ id, data }) => {
  const res = await interactionApi.update(id, data);
  return { id, ...res.data };
});

export const deleteInteraction = createAsyncThunk('crm/deleteInteraction', async (id) => {
  await interactionApi.delete(id);
  return id;
});

export const sendChatMessage = createAsyncThunk(
  'crm/sendChatMessage',
  async ({ message, sessionId, hcpId }) => {
    const res = await chatApi.sendMessage(message, sessionId, hcpId);
    return res.data;
  }
);

// ─── Slice ────────────────────────────────────────────────────────────────────

const crmSlice = createSlice({
  name: 'crm',
  initialState: {
    hcps: [],
    interactions: [],
    products: [],
    selectedHCP: null,
    selectedInteraction: null,
    chatMessages: [],
    isLoading: false,
    isChatLoading: false,
    error: null,
    activeTab: 'form', // 'form' | 'chat'
    lastToolUsed: null,
    sessionId: `session_${Date.now()}`,
  },
  reducers: {
    setSelectedHCP(state, action) {
      state.selectedHCP = action.payload;
    },
    setSelectedInteraction(state, action) {
      state.selectedInteraction = action.payload;
    },
    setActiveTab(state, action) {
      state.activeTab = action.payload;
    },
    addChatMessage(state, action) {
      state.chatMessages.push(action.payload);
    },
    clearChatMessages(state) {
      state.chatMessages = [];
      state.sessionId = `session_${Date.now()}`;
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // fetchHCPs
      .addCase(fetchHCPs.pending, (state) => { state.isLoading = true; })
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.isLoading = false;
        state.hcps = action.payload;
      })
      .addCase(fetchHCPs.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message;
      })

      // fetchInteractions
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.interactions = action.payload;
      })

      // fetchProducts
      .addCase(fetchProducts.fulfilled, (state, action) => {
        state.products = action.payload;
      })

      // createInteraction
      .addCase(createInteraction.fulfilled, (state) => {
        state.isLoading = false;
      })

      // deleteInteraction
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.interactions = state.interactions.filter(i => i.id !== action.payload);
      })

      // sendChatMessage
      .addCase(sendChatMessage.pending, (state) => { state.isChatLoading = true; })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.isChatLoading = false;
        state.lastToolUsed = action.payload.tool_used;
        state.chatMessages.push({
          role: 'assistant',
          content: action.payload.reply,
          tool_used: action.payload.tool_used,
          extracted_data: action.payload.extracted_data,
          interaction_id: action.payload.interaction_id,
          timestamp: new Date().toISOString(),
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.isChatLoading = false;
        state.error = action.error.message;
        state.chatMessages.push({
          role: 'assistant',
          content: '❌ Something went wrong. Please try again.',
          tool_used: null,
          timestamp: new Date().toISOString(),
        });
      });
  },
});

export const {
  setSelectedHCP,
  setSelectedInteraction,
  setActiveTab,
  addChatMessage,
  clearChatMessages,
  clearError,
} = crmSlice.actions;

export default crmSlice.reducer;
