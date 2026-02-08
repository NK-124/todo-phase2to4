// [T008] Chat page implementation

'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import ChatWindow from '@/components/chat/ChatWindow';
import MessageDisplay from '@/components/chat/MessageDisplay';
import ChatInput from '@/components/chat/ChatInput';
import { sendChatMessage, getConversations, getMessages, HF_ChatResponse } from '@/lib/api'; // Updated imports
import { getUserIdFromToken } from '@/lib/auth'; // Import getUserIdFromToken

interface Message {
  role: 'user' | 'model';
  content: string;
}

const CONVERSATION_ID_KEY = 'current_conversation_id'; // LocalStorage key

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const router = useRouter();

  const currentUserId = getUserIdFromToken();

  // Effect to load conversation ID from localStorage and fetch messages
  useEffect(() => {
    if (!currentUserId) {
      router.push('/login');
      return;
    }

    const savedConversationId = localStorage.getItem(CONVERSATION_ID_KEY);
    if (savedConversationId) {
      setConversationId(savedConversationId);
      const fetchMessages = async () => {
        try {
          const fetchedMessages = await getMessages(currentUserId, savedConversationId);
          // Convert fetched messages to the local Message interface
          const formattedMessages: Message[] = fetchedMessages.map(msg => ({
            role: msg.role === 'user' ? 'user' : 'model', // Ensure role is 'user' or 'model'
            content: msg.content,
          }));
          setMessages(formattedMessages);
        } catch (error) {
          console.error('Error fetching messages:', error);
          localStorage.removeItem(CONVERSATION_ID_KEY); // Clear invalid conversation ID
          setConversationId(undefined);
          setMessages([]);
        }
      };
      fetchMessages();
    } else {
      setMessages([]); // Start with empty messages if no conversation ID
    }
  }, [currentUserId, router]); // Re-run if currentUserId or router changes

  // Scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (newMessage: string) => {
    if (!currentUserId) {
      console.error("User ID not available. Redirecting to login.");
      router.push('/login');
      return;
    }

    const userMessage: Message = { role: 'user', content: newMessage };
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    setIsLoading(true);

    try {
      const response: HF_ChatResponse = await sendChatMessage( // Use HF_ChatResponse
        currentUserId,
        newMessage,
        conversationId
      );

      // If a new conversation was created on the backend, save its ID
      if (response.conversation_id && !conversationId) {
        setConversationId(response.conversation_id);
        localStorage.setItem(CONVERSATION_ID_KEY, response.conversation_id);
      }

      const modelResponse: Message = {
        role: 'model',
        content: response.response,
      };
      setMessages((prevMessages) => [...prevMessages, modelResponse]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        role: 'model',
        content: 'I apologize, but I encountered an error. Please try again.',
      };
      setMessages((prevMessages) => [...prevMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearChat = () => {
    localStorage.removeItem(CONVERSATION_ID_KEY); // Clear conversation ID
    setConversationId(undefined); // Reset state
    setMessages([]); // Clear messages
  };

  return (
    <div className="flex flex-col h-screen p-4">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-2xl font-bold">Chatbot</h1> {/* Changed title */}
        <div className="space-x-2">
          <button
            onClick={handleClearChat}
            className="px-4 py-2 bg-yellow-600 text-white rounded-md hover:bg-yellow-700"
          >
            Clear Chat
          </button>
          <button
            onClick={() => router.push('/dashboard')}
            className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
          >
            Exit Chat
          </button>
        </div>
      </div>
      <ChatWindow>
        <div className="flex-grow overflow-y-auto mb-4 p-2">
          {messages.map((msg, index) => (
            <MessageDisplay key={index} role={msg.role} content={msg.content} />
          ))}
          {isLoading && (
            <MessageDisplay role="model" content="Thinking..." />
          )}
          <div ref={messagesEndRef} />
        </div>
        <ChatInput onSendMessage={handleSendMessage} isLoading={isLoading} />
      </ChatWindow>
    </div>
  );
};

export default ChatPage;
