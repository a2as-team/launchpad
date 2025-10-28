import React from 'react';
import type { GTMStrategy } from '../App';
import { Spinner } from './Spinner';

interface Step2_AnalysisProps {
  recommendedModel: GTMStrategy;
  onSelect: (model: GTMStrategy) => void;
  onChooseDifferent: () => void;
  isLoading: boolean;
}

export const Step2_Analysis: React.FC<Step2_AnalysisProps> = ({ recommendedModel, onSelect, onChooseDifferent, isLoading }) => {
  return (
    <div className="text-center">
      <h2 className="text-2xl font-semibold mb-4 text-gray-200">Analysis Complete</h2>
      <p className="text-gray-400 mb-8">
        Based on your idea, we recommend the following Go-To-Market strategy.
      </p>
      <div className="bg-gray-800 p-6 rounded-lg border-2 border-purple-500 max-w-2xl mx-auto">
        <h3 className="text-2xl font-bold text-purple-400 mb-3">{recommendedModel.name}</h3>
        <p className="text-6xl font-bold mb-4">{recommendedModel.viability_score}<span className="text-3xl text-gray-400">/10</span></p>
        <div className="text-left space-y-4">
          <div>
            <h4 className="font-semibold text-green-400">Pros:</h4>
            <ul className="list-disc list-inside text-gray-300">
              {recommendedModel.pros.map((pro, i) => <li key={i}>{pro}</li>)}
            </ul>
          </div>
          <div>
            <h4 className="font-semibold text-red-400">Cons:</h4>
            <ul className="list-disc list-inside text-gray-300">
              {recommendedModel.cons.map((con, i) => <li key={i}>{con}</li>)}
            </ul>
          </div>
          <div>
            <h4 className="font-semibold text-yellow-400">Resources:</h4>
            <p className="text-gray-300">{recommendedModel.resource_requirements}</p>
          </div>
        </div>
      </div>
      <div className="mt-8 flex justify-center gap-4">
        <button
          onClick={() => onSelect(recommendedModel)}
          className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105 flex items-center gap-2"
          disabled={isLoading}
        >
          {isLoading ? (
            <>
              <Spinner />
              Generating...
            </>
          ) : (
            'Generate Kit with this Strategy'
          )}
        </button>
        <button
          onClick={onChooseDifferent}
          className="bg-gray-700 hover:bg-gray-600 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
          disabled={isLoading}
        >
          See Other Options
        </button>
      </div>
    </div>
  );
};
