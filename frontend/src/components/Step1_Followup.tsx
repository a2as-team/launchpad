import React, { useState } from 'react';
import { Spinner } from './Spinner';

interface Step1_FollowupProps {
  question: string;
  onSubmit: (answer: string) => void;
  isLoading: boolean;
}

export const Step1_Followup: React.FC<Step1_FollowupProps> = ({ question, onSubmit, isLoading }) => {
  const [answer, setAnswer] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (answer.trim()) {
      onSubmit(answer);
    }
  };

  return (
    <div className="max-w-[568px] text-center">
      <h2 className="text-2xl font-semibold mb-4 text-gray-200">The agent has a follow-up question:</h2>
      <p className="text-gray-400 mb-6 bg-gray-900 p-4 rounded-lg border border-gray-700">{question}</p>
      <form onSubmit={handleSubmit}>
        <textarea
          className="w-full h-40 bg-gray-900 border border-gray-700 rounded-lg p-4 text-white focus:ring-2 focus:ring-purple-500 focus:outline-none"
          placeholder="Your answer..."
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
          disabled={isLoading}
        />
        <button
          type="submit"
          className="mt-6 w-full sm:w-auto bg-purple-600 hover:bg-purple-700 disabled:bg-purple-800/50 disabled:cursor-not-allowed text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105 flex items-center justify-center"
          disabled={isLoading || !answer.trim()}
        >
          {isLoading ? <Spinner /> : 'Submit Answer'}
        </button>
      </form>
    </div>
  );
};
