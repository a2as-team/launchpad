import React from 'react';
import { Spinner } from './Spinner';

// Assuming GeneratedAsset and GtmModel types are defined in App.tsx
interface Step5_GenerationProps {
  modelName: string;
  progress: Record<string, string>;
  assets: { name: string; type: 'image' | 'text'; content: string }[];
  downloadLink: string | null;
  onDownload: () => void;
  onRestart: () => void;
  isLoading: boolean;
}

const assetTypesToGenerate = [
  'Social Media Image',
  'Landing Page Mockup',
  'Email Blast Copy',
  'Analysis Reports',
];

export const Step5_Generation: React.FC<Step5_GenerationProps> = ({
  modelName,
  progress,
  assets,
  downloadLink,
  onDownload,
  onRestart,
  isLoading,
}) => {
  const completedAssets = Object.keys(progress).filter(
    (key) => progress[key] === 'completed'
  );

  return (
    <div className="text-center">
      <h2 className="text-2xl font-semibold mb-2 text-gray-200">
        Generating Your Launchpad Kit
      </h2>
      <p className="text-gray-400 mb-8">
        Using the <span className="font-bold text-purple-400">{modelName}</span> strategy.
      </p>

      <div className="space-y-4 max-w-md mx-auto text-left">
        {assetTypesToGenerate.map((assetName) => (
          <div
            key={assetName}
            className="bg-gray-800 p-4 rounded-lg flex items-center justify-between"
          >
            <p className="text-gray-300">{assetName}</p>
            <div className="flex items-center gap-2">
              {progress[assetName] === 'completed' ? (
                <span className="text-green-400">✓ Completed</span>
              ) : progress[assetName] === 'generating' ? (
                <>
                  <Spinner />
                  <span className="text-purple-400">Generating...</span>
                </>
              ) : (
                <span className="text-gray-500">Pending</span>
              )}
            </div>
          </div>
        ))}
      </div>

      {isLoading && (
        <div className="mt-8">
          <p className="text-gray-400 animate-pulse">
            Hang tight! Launchpad is working its magic...
          </p>
        </div>
      )}

      {!isLoading && downloadLink && (
        <div className="mt-10">
          <h3 className="text-xl font-semibold mb-6">Your kit is ready!</h3>
          <div className="flex justify-center gap-4">
            <button
              onClick={onDownload}
              className="bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
            >
              Download Kit (.zip)
            </button>
            <button
              onClick={onRestart}
              className="bg-gray-700 hover:bg-gray-600 text-white font-bold py-3 px-8 rounded-lg transition-transform transform hover:scale-105"
            >
              Start Over
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
