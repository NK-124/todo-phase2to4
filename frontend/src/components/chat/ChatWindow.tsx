// [T007] ChatWindow component

import React from 'react';

interface ChatWindowProps {
  children: React.ReactNode;
}

const ChatWindow: React.FC<ChatWindowProps> = ({ children }) => {
  return (
    <div className="flex flex-col h-full bg-gray-100 rounded-lg shadow-md p-4">
      {children}
    </div>
  );
};

export default ChatWindow;
