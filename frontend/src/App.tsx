import React, { useState, useEffect, useCallback } from 'react';
import { v4 as uuidv4 } from 'uuid';
import { Step1_Input } from './components/Step1_Input';
import { Step1_Followup } from './components/Step1_Followup';
import { Step2_Analysis } from './components/Step2_Analysis';
import { Step3_Selection } from './components/Step3_Selection';
import { Step4_Generation } from './components/Step4_Generation';
import { StepIndicator } from './components/StepIndicator';
import { LaunchpadIcon } from './components/icons';
import './App.css';

// Type definitions
export interface GTMStrategy {
  name: string;
  pros: string[];
  cons: string[];
  resource_requirements: string;
  viability_score: number;
}

export interface GeneratedAsset {
  name: string;
  type: 'image' | 'text';
  content: string;
}

const App: React.FC = () => {
  const [step, setStep] = useState(1);
  const [followUpQuestion, setFollowUpQuestion] = useState<string | null>(null);
  const [gtmStrategies, setGtmStrategies] = useState<GTMStrategy[]>([]);
  const [recommendedModel, setRecommendedModel] = useState<GTMStrategy | null>(null);
  const [chosenGtmModel, setChosenGtmModel] = useState<GTMStrategy | null>(null);
  const [generatedAssets, setGeneratedAssets] = useState<GeneratedAsset[]>([]);
  const [downloadLink, setDownloadLink] = useState<string | null>(null);
  
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [generationProgress, setGenerationProgress] = useState<Record<string, string>>({});
  
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isHealthy, setIsHealthy] = useState(false);

  const appName = 'app';
  const userId = 'user-123';

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('/api/docs');
        if (response.ok) setIsHealthy(true);
        else setError('Backend is not healthy.');
      } catch (err) {
        setError('Failed to connect to the backend.');
      }
    };
    checkHealth();
  }, []);

  const createSession = async (): Promise<string> => {
    const generatedSessionId = uuidv4();
    const response = await fetch(`/api/apps/${appName}/users/${userId}/sessions/${generatedSessionId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" }
    });
    if (!response.ok) {
      throw new Error(`Failed to create session: ${response.status} ${response.statusText}`);
    }
    const data = await response.json();
    return data.id;
  };

  const sendMessage = useCallback(async (message: string) => {
    try {
      let currentSessionId = sessionId;
      if (!currentSessionId) {
        const newSessionId = await createSession();
        setSessionId(newSessionId);
        currentSessionId = newSessionId;
      }

      const response = await fetch('/api/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Session-Id': currentSessionId,
        },
        body: JSON.stringify({
          appName,
          userId,
          sessionId: currentSessionId,
          newMessage: { parts: [{ text: message }], role: 'user' },
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return response.json();
    } catch (err) {
      setError('An error occurred while communicating with the agent.');
      console.error(err);
      return null;
    }
  }, [appName, userId, sessionId]);

  const processAgentResponse = useCallback((data: any) => {
    if (!data || !Array.isArray(data)) return;

    // First, check for GTM strategies, as this is a primary workflow step
    const gtmMessage = data.find((msg: any) => msg.author === 'gtm_agent' && msg.actions?.stateDelta?.gtm_analysis?.strategies);
    if (gtmMessage) {
      const strategies = gtmMessage.actions.stateDelta.gtm_analysis.strategies;
      setGtmStrategies(strategies);
      setRecommendedModel(strategies.reduce((prev: GTMStrategy, current: GTMStrategy) => (prev.viability_score > current.viability_score) ? prev : current));
      setFollowUpQuestion(null);
      setStep(2);
      return;
    }

    // If no GTM strategies, search the entire response for the final download link from the tool
    let downloadPath: string | null = null;
    for (const msg of data) {
      if (msg.author === 'launchpad_kit_agent' && msg.content?.parts) {
        for (const part of msg.content.parts) {
          if (part.functionResponse?.name === 'create_launchpad_kit_zip') {
            const resultText = part.functionResponse.response?.result;
            if (typeof resultText === 'string' && resultText.startsWith('Launchpad Kit saved to')) {
              downloadPath = resultText.split(' ').pop() || null;
              break;
            }
          }
        }
      }
      if (downloadPath) break;
    }

    if (downloadPath) {
      setDownloadLink(`/${downloadPath}`);
      setGeneratedAssets([{ name: 'launchpad_kit.zip', type: 'text', content: downloadPath }]);
      setFollowUpQuestion(null);
      return;
    }

    // If nothing else, check for a follow-up question from the main agent
    const lastMessage = data[data.length - 1];
    if (lastMessage?.author === 'launchpad_agent' && lastMessage?.content?.parts[0]?.text) {
      setFollowUpQuestion(lastMessage.content.parts[0].text);
      setStep(1);
    }
  }, [setGtmStrategies, setRecommendedModel, setFollowUpQuestion, setStep, setDownloadLink, setGeneratedAssets]);

  const handleStartAnalysis = useCallback(async (input: { idea: string }) => {
    setIsLoading(true);
    setError(null);
    const data = await sendMessage(input.idea);
    processAgentResponse(data);
    setIsLoading(false);
  }, [sendMessage, processAgentResponse]);

  const handleFollowUpSubmit = useCallback(async (answer: string) => {
    setIsLoading(true);
    setError(null);
    const data = await sendMessage(answer);
    processAgentResponse(data);
    setIsLoading(false);
  }, [sendMessage, processAgentResponse]);

  const handleSelectGtmModel = (model: GTMStrategy) => {
    setChosenGtmModel(model);
    setStep(4);
    handleGenerateAssets(model);
  };
  
  const handleGoToSelection = () => {
    setStep(3);
  };

  const handleGenerateAssets = useCallback(async (model: GTMStrategy) => {
      setIsLoading(true);
      setError(null);
      setGeneratedAssets([]);
      setGenerationProgress({});
      try {
        // Simulate progress for media assets, which are generated first
        setGenerationProgress({ 'Landing Page Mockup': 'generating' });
        await new Promise(res => setTimeout(res, 1000));
        setGenerationProgress(prev => ({ ...prev, 'Landing Page Mockup': 'completed', 'Social Media Post': 'generating' }));
        await new Promise(res => setTimeout(res, 1000));
        setGenerationProgress(prev => ({ ...prev, 'Social Media Post': 'completed', 'Email Blast Copy': 'generating' }));
        await new Promise(res => setTimeout(res, 1000));
        
        // Mark media assets as done and start the report generation step
        setGenerationProgress(prev => ({ ...prev, 'Email Blast Copy': 'completed', 'Analysis Reports': 'generating' }));
        
        // Call the agent to perform the final step: creating reports and zipping everything
        const data = await sendMessage(`My chosen GTM strategy is ${model.name}`);
        processAgentResponse(data);

        // Mark the final step as complete
        setGenerationProgress(prev => ({ ...prev, 'Analysis Reports': 'completed' }));
      } catch (e) {
        console.error(e);
        setError(e instanceof Error ? e.message : 'An unknown error occurred during asset generation.');
      } finally {
        setIsLoading(false);
      }
    }, [sendMessage, processAgentResponse]);

  const handleDownloadKit = useCallback(() => {
    if (downloadLink) {
      window.open(downloadLink, '_blank');
    }
  }, [downloadLink]);

  const handleRestart = () => {
    setStep(1);
    setFollowUpQuestion(null);
    setGtmStrategies([]);
    setRecommendedModel(null);
    setChosenGtmModel(null);
    setGeneratedAssets([]);
    setDownloadLink(null);
    setIsLoading(false);
    setError(null);
    setGenerationProgress({});
    setSessionId(null);
  };

  const renderStep = () => {
    switch (step) {
      case 1:
        if (followUpQuestion) {
          return <Step1_Followup question={followUpQuestion} onSubmit={handleFollowUpSubmit} isLoading={isLoading} />;
        }
        return <Step1_Input onNext={handleStartAnalysis} isLoading={isLoading} />;
      case 2:
        return recommendedModel && <Step2_Analysis recommendedModel={recommendedModel} onSelect={handleSelectGtmModel} onChooseDifferent={handleGoToSelection} />;
      case 3:
        return <Step3_Selection models={gtmStrategies} onSelect={handleSelectGtmModel} />;
      case 4:
        return chosenGtmModel && (
          <Step4_Generation
            modelName={chosenGtmModel.name}
            progress={generationProgress}
            assets={generatedAssets}
            downloadLink={downloadLink}
            onDownload={handleDownloadKit}
            onRestart={handleRestart}
            isLoading={isLoading}
          />
        );
      default:
        return <div>Invalid step</div>;
    }
  };

  if (!isHealthy) {
    return (
      <div className="bg-gray-900 text-white min-h-screen flex items-center justify-center">
        <p className="text-lg">{error || 'Connecting to the backend...'}</p>
      </div>
    );
  }

  return (
    <div className='w-dvw'>
      <div className="bg-gray-900 text-white min-h-screen font-sans flex flex-col items-center p-4 sm:p-6 md:p-8">
      <div className="min-w-[568px] max-w-[900px] mx-auto">
        <header className="text-center mb-8">
          <div className="flex items-center justify-center gap-4 mb-2">
            <LaunchpadIcon />
            <h1 className="text-4xl sm:text-5xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-indigo-500">
              Launchpad
            </h1>
          </div>
          <p className="text-gray-400 text-lg">Your AI Go-To-Market Strategist</p>
        </header>
        
        <main className="bg-gray-800/50 rounded-2xl shadow-2xl shadow-purple-500/10 p-6 sm:p-8 md:p-10 border border-gray-700">
          <StepIndicator currentStep={step} />
          {error && <div className="bg-red-500/20 border border-red-500 text-red-300 p-3 rounded-lg my-4 text-center">{error}</div>}
          <div className="mt-8">
            {renderStep()}
          </div>
        </main>
      </div>
    </div>
    </div>
    
  );
};

export default App;