function AnalysisDisplay({ analysis }) {
  if (!analysis) {
    return null
  }

  const { narrative, talking_points, objection_responses, token_usage } = analysis

  const objectionLabels = {
    ehr_reports: "How is this different from our EHR reports?",
    timeline: "How long until we see results?",
    surgeon_engagement: "What if our surgeons don't engage?",
    numbers_seem_high: "These ROI numbers seem optimistic",
  }

  return (
    <div className="analysis-display">
      <h2 className="section-title">AI Analysis</h2>

      {narrative && (
        <div className="analysis-card">
          <h3>Executive Summary</h3>
          <p className="narrative-text">{narrative}</p>
        </div>
      )}

      {talking_points && talking_points.length > 0 && (
        <div className="analysis-card">
          <h3>Talking Points</h3>
          <ul className="talking-points">
            {talking_points.map((point, index) => (
              <li key={index}>{point}</li>
            ))}
          </ul>
        </div>
      )}

      {objection_responses && Object.keys(objection_responses).length > 0 && (
        <div className="analysis-card">
          <h3>Objection Handling</h3>
          {Object.entries(objection_responses).map(([key, response]) => (
            <div key={key} className="objection-item">
              <h4>{objectionLabels[key] || key}</h4>
              <p>{response}</p>
            </div>
          ))}
        </div>
      )}

      {token_usage && (
        <div className="token-usage">
          Tokens used: {token_usage.total_input} input / {token_usage.total_output} output
          (${token_usage.cost_usd.toFixed(4)})
        </div>
      )}
    </div>
  )
}

export default AnalysisDisplay
