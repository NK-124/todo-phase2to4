// [T007] MessageDisplay component

import React from 'react';

interface MessageProps {
  role: 'user' | 'model';
  content: string;
}

const MessageDisplay: React.FC<MessageProps> = ({ role, content }) => {
  const isUser = role === 'user';
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-2`}>
      <div
        className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
          isUser
            ? 'bg-blue-500 text-white rounded-br-none'
            : 'bg-gray-300 text-gray-800 rounded-bl-none'
        }`}
      >
        <p className="text-sm">{content}</p>
      </div>
    </div>
  );
};

export default MessageDisplay;
