import React, { useState } from 'react';

interface Step4_SocialPostConfirmationProps {
  imagePrompt: string;
  onConfirm: (prompt: string) => void;
  isLoading: boolean;
}

export const Step4_SocialPostConfirmation: React.FC<Step4_SocialPostConfirmationProps> = ({
  imagePrompt,
  onConfirm,
  isLoading,
}) => {
  const [prompt, setPrompt] = useState(imagePrompt);
  const [isEditing, setIsEditing] = useState(false);

  const handleConfirm = () => {
    onConfirm(prompt);
  };

  return (
    <div className="text-center">
      <h2 className="text-2xl font-semibold mb-2 text-gray-200">
        Confirm Social Media Image
      </h2>
      <p className="text-gray-400 mb-6">
        The agent has suggested the following prompt for the social media image.
      </p>

      <div className="bg-gray-800 p-4 rounded-lg text-left mb-6">
        {isEditing ? (
          <textarea
            className="w-full bg-gray-900 text-white p-2 rounded-md border border-gray-700 focus:ring-2 focus:ring-purple-500"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={3}
          />
        ) : (
          <p className="text-gray-300 italic">"{prompt}"</p>
        )}
      </div>

      <div className="flex justify-center gap-4">
        {isEditing ? (
          <button
            onClick={() => {
              setIsEditing(false);
              handleConfirm();
            }}
            className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
            disabled={isLoading}
          >
            {isLoading ? 'Submitting...' : 'Submit New Prompt'}
          </button>
        ) : (
          <>
            <button
              onClick={handleConfirm}
              className="bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
              disabled={isLoading}
            >
              {isLoading ? 'Generating...' : 'Approve & Generate'}
            </button>
            <button
              onClick={() => setIsEditing(true)}
              className="bg-gray-700 hover:bg-gray-600 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
              disabled={isLoading}
            >
              Edit Prompt
            </button>
          </>
        )}
      </div>
    </div>
  );
};
