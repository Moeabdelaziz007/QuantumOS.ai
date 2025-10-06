// API Configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const API_ENDPOINTS = {
  // Identity endpoints
  CREATE_IDENTITY: `${API_BASE_URL}/v1/identity/create`,
  CREATE_SIMPLE_IDENTITY: `${API_BASE_URL}/v1/identity/create-simple`,
  GET_IDENTITY: (id: string) => `${API_BASE_URL}/v1/identity/${id}`,
  GET_ALL_IDENTITIES: `${API_BASE_URL}/v1/identity/`,
  
  // Knowledge endpoints
  EMBED_KNOWLEDGE: `${API_BASE_URL}/v1/knowledge/embed`,
  QUERY_KNOWLEDGE: `${API_BASE_URL}/v1/knowledge/query`,
  GET_KNOWLEDGE: (id: string) => `${API_BASE_URL}/v1/knowledge/${id}`,
  GET_KNOWLEDGE_GRAPH: (id: string) => `${API_BASE_URL}/v1/knowledge/${id}/graph`,
  
  // Conversation endpoints
  CREATE_CONVERSATION: `${API_BASE_URL}/v1/conversations`,
  GET_CONVERSATION: (id: string) => `${API_BASE_URL}/v1/conversations/${id}`,
  ADD_MESSAGE: (id: string) => `${API_BASE_URL}/v1/conversations/${id}/messages`,
  
  // Task endpoints
  CREATE_TASK: `${API_BASE_URL}/v1/tasks`,
  GET_TASKS: (id: string) => `${API_BASE_URL}/v1/tasks/${id}`,
  UPDATE_TASK: (id: string) => `${API_BASE_URL}/v1/tasks/${id}`,
  
  // Synthesis endpoints
  PROJECT_SYNTHESIS: `${API_BASE_URL}/v1/synthesis/project`,
  AGENT_SYNTHESIS: `${API_BASE_URL}/v1/agents/project-synthesis`,
  
  // Health check
  HEALTH: `${API_BASE_URL}/health`,
};

export default API_ENDPOINTS;
