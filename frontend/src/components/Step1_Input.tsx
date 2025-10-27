import React, { useState } from 'react';
import { Spinner } from './Spinner';

interface Step1_InputProps {
  onNext: (input: { idea: string }) => void;
  isLoading: boolean;
}

export const Step1_Input: React.FC<Step1_InputProps> = ({ onNext, isLoading }) => {
  const [idea, setIdea] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (idea.trim()) {
      onNext({ idea });
    }
  };

  return (
    <div className="text-center">
      <h2 className="text-2xl font-semibold mb-4 text-gray-200">Describe Your Product Idea</h2>
      <p className="text-gray-400 mb-6">
        What is your product? Who is it for? What problem does it solve?
      </p>
      <form onSubmit={handleSubmit}>
        <textarea
          className="w-full h-40 bg-gray-900 border border-gray-700 rounded-lg p-4 text-white focus:ring-2 focus:ring-purple-500 focus:outline-none"
          placeholder="e.g., A social network for book lovers to share recommendations and host virtual book clubs..."
          value={idea}
          onChange={(e) => setIdea(e.target.value)}
          disabled={isLoading}
        />
        <button
          type="submit"
          className="mt-6 w-full sm:w-auto bg-purple-600 hover:bg-purple-700 disabled:bg-purple-800/50 disabled:cursor-not-allowed text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105 flex items-center justify-center"
          disabled={isLoading || !idea.trim()}
        >
          {isLoading ? <Spinner /> : 'Start Analysis'}
        </button>
      </form>
    </div>
  );
};
