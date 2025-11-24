import { useState } from 'react';
import './Stage2.css';

export default function Stage2({ rankings, labelToModel, aggregateRankings }) {
  const [activeTab, setActiveTab] = useState(0);

  if (!rankings || rankings.length === 0) {
    return null;
  }

  const getModelName = (label) => {
    // Handle "Response A" or just "A"
    const char = label.includes('Response') ? label.split(' ')[1] : label;
    const fullLabel = `Response ${char}`;
    if (labelToModel && labelToModel[fullLabel]) {
      return labelToModel[fullLabel].split('/')[1] || labelToModel[fullLabel];
    }
    return label;
  };

  const currentRanking = rankings[activeTab];
  const parsed = currentRanking.parsed_ranking || {};

  return (
    <div className="stage stage2">
      <h3 className="stage-title">Stage 2: Peer Rankings (Efficiency Mode)</h3>

      <div className="tabs">
        {rankings.map((rank, index) => (
          <button
            key={index}
            className={`tab ${activeTab === index ? 'active' : ''}`}
            onClick={() => setActiveTab(index)}
          >
            {rank.model.split('/')[1] || rank.model}
          </button>
        ))}
      </div>

      <div className="tab-content">
        <div className="ranking-model">
          Reviewer: <strong>{currentRanking.model.split('/')[1]}</strong>
        </div>

        {Object.keys(parsed).length > 0 ? (
          <div className="review-card">
            <div className="review-section best">
              <div className="review-header">
                <span className="badge best-badge">BEST</span>
                <span className="model-name">{getModelName(parsed.best)}</span>
                <span className="score">Score: {parsed.score}/10</span>
              </div>
              <p className="review-reason">{parsed.why_best}</p>
            </div>

            <div className="review-section worst">
              <div className="review-header">
                <span className="badge worst-badge">WORST</span>
                <span className="model-name">{getModelName(parsed.worst)}</span>
              </div>
              <p className="review-reason">{parsed.why_worst}</p>
            </div>
          </div>
        ) : (
          <div className="raw-content">
            <p><em>Could not parse structured review. Raw output:</em></p>
            <pre>{currentRanking.ranking}</pre>
          </div>
        )}
      </div>

      {aggregateRankings && aggregateRankings.length > 0 && (
        <div className="aggregate-rankings">
          <h4>Aggregate Stats</h4>
          <div className="aggregate-grid">
            <div className="aggregate-header">
              <span>Model</span>
              <span>Avg Score</span>
              <span>Best Votes</span>
              <span>Worst Votes</span>
            </div>
            {aggregateRankings.map((agg, index) => (
              <div key={index} className="aggregate-row">
                <span className="rank-model">
                  {agg.model.split('/')[1] || agg.model}
                </span>
                <span className="rank-score">
                  {agg.average_score}
                </span>
                <span className="rank-votes best">
                  {agg.best_votes}
                </span>
                <span className="rank-votes worst">
                  {agg.worst_votes}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
