import React from 'react';
import type { GTMStrategy } from '../App'; // Assuming types are in App.tsx for now

interface Step3_SelectionProps {
  models: GTMStrategy[];
  onSelect: (model: GTMStrategy) => void;
}

export const Step3_Selection: React.FC<Step3_SelectionProps> = ({ models, onSelect }) => {
  return (
    <div className="text-center">
      <h2 className="text-2xl font-semibold mb-4 text-gray-200">Choose Your Go-To-Market Strategy</h2>
      <p className="text-gray-400 mb-8">
        Select the strategy that best fits your product, resources, and goals.
      </p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {models.map((model) => (
          <div
            key={model.name}
            className="bg-gray-800 p-6 rounded-lg border border-gray-700 hover:border-purple-500 cursor-pointer transition-all transform hover:-translate-y-1"
            onClick={() => onSelect(model)}
          >
            <h3 className="text-xl font-bold text-purple-400 mb-3">{model.name}</h3>
            <p className="text-5xl font-bold mb-4">{model.viability_score}<span className="text-2xl text-gray-400">/10</span></p>
            <div className="text-left space-y-4">
              <div>
                <h4 className="font-semibold text-green-400">Pros:</h4>
                <ul className="list-disc list-inside text-gray-300 text-sm">
                  {model.pros.map((pro, i) => <li key={i}>{pro}</li>)}
                </ul>
              </div>
              <div>
                <h4 className="font-semibold text-red-400">Cons:</h4>
                <ul className="list-disc list-inside text-gray-300 text-sm">
                  {model.cons.map((con, i) => <li key={i}>{con}</li>)}
                </ul>
              </div>
              <div>
                <h4 className="font-semibold text-yellow-400">Resources:</h4>
                <p className="text-gray-300 text-sm">{model.resource_requirements}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
