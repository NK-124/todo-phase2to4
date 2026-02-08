// frontend/src/lib/api.ts
// import { getToken } from './auth'; // Removed as token is HttpOnly

const API_BASE_URL = '/api/v1'; // Base URL for your FastAPI backend, relative to the ingress

interface RequestOptions extends RequestInit {
  headers?: Record<string, string>;
}

export const fetchApi = async (
  endpoint: string,
  options: RequestOptions = {}
) => {
  // No need to get token from client-side for HttpOnly cookies, browser handles it
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  // The browser will automatically send the HttpOnly cookie with the request,
  // so no need to manually add an Authorization header here.
  // if (token) {
  //   headers['Authorization'] = `Bearer ${token}`;
  // }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
    credentials: 'include', // Crucial for sending cookies with cross-origin requests
  });

  // Handle common error responses
  if (response.status === 401) {
    // Optionally redirect to login or clear token
    console.error('Unauthorized: Invalid or expired token, redirecting to login.');
    if (typeof window !== 'undefined') {
      window.location.href = '/login';
    }
  }
  // Handle 204 No Content responses
  if (response.status === 204) {
    return null; // No content to parse
  }

  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || 'API request failed');
  }

  return response.json();
};

export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'model';
  content: string;
  model_used: string | null;
  created_at: string;
}

export interface Conversation {
  id: string;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface HF_ChatResponse { // Renamed from ChatResponse for Hugging Face
  conversation_id: string;
  response: string;
  tool_calls: any[]; // Adjust type as needed
  executed_tool_outputs: any[]; // Adjust type as needed
  model_used: string;
}

export const sendChatMessage = async (
  userId: string,
  message: string,
  conversationId?: string,
  useProModel?: boolean
): Promise<HF_ChatResponse> => {
  const body: {
    message_content: string;
    conversation_id?: string;
    use_pro_model?: boolean;
  } = {
    message_content: message,
  };

  if (conversationId) {
    body.conversation_id = conversationId;
  }
  if (useProModel) {
    body.use_pro_model = useProModel;
  }

  return fetchApi(`/${userId}/chat`, {
    method: 'POST',
    body: JSON.stringify(body),
  });
};

export const getConversations = async (userId: string): Promise<Conversation[]> => {
  return fetchApi(`/${userId}/conversations`);
};

export const getMessages = async (userId: string, conversationId: string): Promise<Message[]> => {
  return fetchApi(`/${userId}/conversations/${conversationId}/messages`);
};
