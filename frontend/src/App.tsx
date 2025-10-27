import { useState } from 'react';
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

  const handleIdeaSubmit = async () => {
    try {
      const response = await fetch('/api/invoke', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input: idea, enable_async: true }),
      });
      const data = await response.json();
      if (data.output.intermediate_steps[0].tool_output.questions) {
        setFollowUpQuestions(data.output.intermediate_steps[0].tool_output.questions);
      } else {
        // Handle case where there are no follow-up questions
        // For now, we'll assume the next step is GTM strategies
        const gtmResponse = await fetch('/api/invoke', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ input: '', }),
        });
        const gtmData = await gtmResponse.json();
        setGtmStrategies(gtmData.output.gtm_analysis.strategies);
      }
    } catch (err) {
      setError('An error occurred while communicating with the agent.');
      console.error(err);
    }
  };

  const handleAnswerChange = (question, answer) => {
    setAnswers({ ...answers, [question]: answer });
  };

  const handleFollowUpSubmit = async () => {
    try {
      const response = await fetch('/api/invoke', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input: JSON.stringify(answers) }),
      });
      const data = await response.json();
      setGtmStrategies(data.output.gtm_analysis.strategies);
    } catch (err) {
      setError('An error occurred while communicating with the agent.');
      console.error(err);
    }
  };

  const handleGtmStrategySelect = async (strategy) => {
    setSelectedGtmStrategy(strategy);
    setGeneratingAssets(true);
    try {
      const response = await fetch('/api/invoke', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input: `My chosen GTM strategy is ${strategy.name}` }),
      });
      const data = await response.json();
      setDownloadLink(data.output);
    } catch (err) {
      setError('An error occurred while generating the assets.');
      console.error(err);
    } finally {
      setGeneratingAssets(false);
    }
  };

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