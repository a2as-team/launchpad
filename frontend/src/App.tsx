import { useState, useEffect } from 'react';
import { v4 as uuidv4 } from 'uuid';
import './App.css';

function App() {
  const [idea, setIdea] = useState('');
  const [followUpQuestions, setFollowUpQuestions] = useState([]);
  const [gtmStrategies, setGtmStrategies] = useState([]);
  const [selectedGtmStrategy, setSelectedGtmStrategy] = useState(null);
  const [generatingAssets, setGeneratingAssets] = useState(false);
  const [downloadLink, setDownloadLink] = useState('');
  const [answers, setAnswers] = useState({});
  const [error, setError] = useState('');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isHealthy, setIsHealthy] = useState(false);

  const appName = 'app';
  const userId = 'u_999'; // In a real app, this would be dynamic

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('/api/docs');
        if (response.ok) {
          setIsHealthy(true);
        } else {
          setError('Backend is not healthy.');
        }
      } catch (err) {
        setError('Failed to connect to the backend.');
        console.error(err);
      }
    };
    checkHealth();
  }, []);

    const createSession = async (): Promise<{userId: string, sessionId: string, appName: string}> => {
    const generatedSessionId = uuidv4();
    const response = await fetch(`/api/apps/app/users/u_999/sessions/${generatedSessionId}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      }
    });
    
    if (!response.ok) {
      throw new Error(`Failed to create session: ${response.status} ${response.statusText}`);
    }
    
    const data = await response.json();
    return {
      userId: data.userId,
      sessionId: data.id,
      appName: data.appName
    };
  };

  const sendMessage = async (message) => {

    try {
      let currentUserId = userId;
      let currentSessionId = sessionId;
      let currentAppName = appName;

      if (!currentSessionId || !currentUserId || !currentAppName) {
        console.log('Creating new session...');
        const sessionData = await createSession();
        currentUserId = sessionData.userId;
        currentSessionId = sessionData.sessionId;
        currentAppName = sessionData.appName;
        
        // setUserId(currentUserId);
        setSessionId(currentSessionId);
        // setAppName(currentAppName);
        console.log('Session created successfully:', { currentUserId, currentSessionId, currentAppName });
      }


      console.log('so session should be', sessionId)
            console.log('so session should be', currentSessionId)


      const response = await fetch('/api/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          appName,
          userId,
          sessionId: currentSessionId,
                      newMessage: {
              parts: [{ text: message }],
              role: "user"
            },
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // if (!sessionId) {
      //   const newSessionId = response.headers.get('X-Session-Id');
      //   setSessionId(newSessionId);
      // }

      const data = await response.json();
      return data;
    } catch (err) {
      setError('An error occurred while communicating with the agent.');
      console.error(err);
      return null;
    }
  };

  const handleIdeaSubmit = async () => {
    const data = await sendMessage(idea);
    if (data) {
      if (data.output?.intermediate_steps[0]?.tool_output?.questions) {
        setFollowUpQuestions(data.output.intermediate_steps[0].tool_output.questions);
      } else if (data.output?.gtm_analysis?.strategies) {
        setGtmStrategies(data.output.gtm_analysis.strategies);
      } else if (typeof data.output === 'string' && data.output.includes('Please select one of the GTM strategies')) {
        // This case handles when the agent returns the strategies and asks for selection in one turn.
        setGtmStrategies(data.output?.gtm_analysis?.strategies || []);
      }
    }
  };

  const handleAnswerChange = (question, answer) => {
    setAnswers({ ...answers, [question]: answer });
  };

  const handleFollowUpSubmit = async () => {
    const data = await sendMessage(JSON.stringify(answers));
    if (data && data.output?.gtm_analysis?.strategies) {
      setGtmStrategies(data.output.gtm_analysis.strategies);
    }
  };

  const handleGtmStrategySelect = async (strategy) => {
    setSelectedGtmStrategy(strategy);
    setGeneratingAssets(true);
    const data = await sendMessage(`My chosen GTM strategy is ${strategy.name}`);
    if (data) {
      setDownloadLink(data.output);
    }
    setGeneratingAssets(false);
  };

  if (!isHealthy) {
    return (
      <div className="App">
        <header className="App-header">
          <h1>Launchpad Kit Generator</h1>
        </header>
        <main>
          <p className="error">Connecting to the backend... {error}</p>
        </main>
      </div>
    );
  }

  return (
    <div className="App">
      <header className="App-header">
        <h1>Launchpad Kit Generator</h1>
      </header>
      <main>
        {error && <p className="error">{error}</p>}

        {!followUpQuestions.length && !gtmStrategies.length && !generatingAssets && !downloadLink && (
          <div className="idea-submission">
            <h2>Tell us about your idea</h2>
            <textarea
              value={idea}
              onChange={(e) => setIdea(e.target.value)}
              placeholder="Describe your product or service..."
            />
            <button onClick={handleIdeaSubmit}>Submit</button>
          </div>
        )}

        {followUpQuestions.length > 0 && !gtmStrategies.length && (
          <div className="follow-up-questions">
            <h2>The agent has some follow-up questions:</h2>
            {followUpQuestions.map((question, index) => (
              <div key={index} className="question">
                <label>{question}</label>
                <input
                  type="text"
                  onChange={(e) => handleAnswerChange(question, e.target.value)}
                />
              </div>
            ))}
            <button onClick={handleFollowUpSubmit}>Submit Answers</button>
          </div>
        )}

        {gtmStrategies.length > 0 && !selectedGtmStrategy && (
          <div className="gtm-strategy-selection">
            <h2>Select your Go-To-Market Strategy</h2>
            <div className="strategies">
              {gtmStrategies.map((strategy, index) => (
                <div key={index} className="strategy-card" onClick={() => handleGtmStrategySelect(strategy)}>
                  <h3>{strategy.name}</h3>
                  <p>Viability Score: {strategy.viability_score}/10</p>
                  <div className="details">
                    <div>
                      <h4>Pros:</h4>
                      <ul>
                        {strategy.pros.map((pro, i) => <li key={i}>{pro}</li>)}
                      </ul>
                    </div>
                    <div>
                      <h4>Cons:</h4>
                      <ul>
                        {strategy.cons.map((con, i) => <li key={i}>{con}</li>)}
                      </ul>
                    </div>
                  </div>
                  <p><strong>Resources:</strong> {strategy.resource_requirements}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {generatingAssets && (
          <div className="generating-assets">
            <h2>Generating your Launchpad Kit...</h2>
            <p>This may take a few moments.</p>
          </div>
        )}

        {downloadLink && (
          <div className="download-section">
            <h2>Your Launchpad Kit is ready!</h2>
            <a href={downloadLink} download>
              <button>Download Now</button>
            </a>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;