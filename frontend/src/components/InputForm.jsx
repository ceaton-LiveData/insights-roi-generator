import { useState } from 'react'
import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

function InputForm({ inputs, onChange, onCalculate, onAnalyze, loading }) {
  const [showReporting, setShowReporting] = useState(true)
  const [showImplementation, setShowImplementation] = useState(false)
  const [showOrDashboard, setShowOrDashboard] = useState(false)
  const [showPricing, setShowPricing] = useState(false)

  const handleChange = (field) => (e) => {
    const value = e.target.type === 'number' ? parseFloat(e.target.value) || 0 : e.target.value
    onChange(field, value)
  }

  return (
    <div className="input-form">
      <h2 className="section-title">Facility Inputs</h2>

      <div className="form-grid">
        <div className="form-group">
          <label>
            Operating Rooms
            <Tooltip text={TOOLTIPS.or_count} />
          </label>
          <input
            type="number"
            value={inputs.or_count}
            onChange={handleChange('or_count')}
            min="1"
          />
        </div>

        <div className="form-group">
          <label>
            OR Days per Year
            <Tooltip text={TOOLTIPS.or_days_per_year} />
          </label>
          <input
            type="number"
            value={inputs.or_days_per_year}
            onChange={handleChange('or_days_per_year')}
            min="1"
            max="365"
          />
        </div>

        <div className="form-group">
          <label>
            Annual Cases
            <Tooltip text={TOOLTIPS.annual_cases} />
          </label>
          <input
            type="number"
            value={inputs.annual_cases}
            onChange={handleChange('annual_cases')}
            min="1"
            step="100"
          />
        </div>

        <div className="form-group">
          <label>
            OR Cost per Minute ($)
            <Tooltip text={TOOLTIPS.or_cost_per_minute} />
          </label>
          <input
            type="number"
            value={inputs.or_cost_per_minute}
            onChange={handleChange('or_cost_per_minute')}
            min="1"
          />
        </div>

        <div className="form-group">
          <label>
            Revenue per Case ($)
            <Tooltip text={TOOLTIPS.revenue_per_case} />
          </label>
          <input
            type="number"
            value={inputs.revenue_per_case}
            onChange={handleChange('revenue_per_case')}
            min="1"
          />
        </div>

        <div className="form-group">
          <label>
            Block Utilization (%)
            <Tooltip text={TOOLTIPS.block_utilization_pct} />
          </label>
          <input
            type="number"
            value={inputs.block_utilization_pct}
            onChange={handleChange('block_utilization_pct')}
            min="0"
            max="100"
          />
        </div>

        <div className="form-group">
          <label>
            Prime Time Utilization (%)
            <Tooltip text={TOOLTIPS.prime_time_utilization_pct} />
          </label>
          <input
            type="number"
            value={inputs.prime_time_utilization_pct}
            onChange={handleChange('prime_time_utilization_pct')}
            min="0"
            max="100"
          />
        </div>

        <div className="form-group">
          <label>
            FCOTS (%)
            <Tooltip text={TOOLTIPS.fcots_pct} />
          </label>
          <input
            type="number"
            value={inputs.fcots_pct}
            onChange={handleChange('fcots_pct')}
            min="0"
            max="100"
          />
        </div>

        <div className="form-group">
          <label>
            Median Turnover (min)
            <Tooltip text={TOOLTIPS.median_turnover_minutes} />
          </label>
          <input
            type="number"
            value={inputs.median_turnover_minutes}
            onChange={handleChange('median_turnover_minutes')}
            min="0"
          />
        </div>

        <div className="form-group">
          <label>
            Cancellation Rate (%)
            <Tooltip text={TOOLTIPS.cancellation_rate_pct} />
          </label>
          <input
            type="number"
            value={inputs.cancellation_rate_pct}
            onChange={handleChange('cancellation_rate_pct')}
            min="0"
            max="100"
          />
        </div>

      </div>

      <h2
        className="section-title collapsible"
        onClick={() => setShowReporting(!showReporting)}
      >
        <span className={`collapse-icon ${showReporting ? 'expanded' : ''}`}>▶</span>
        Reporting & Projections
      </h2>

      {showReporting && (
        <div className="form-grid">
          <div className="form-group">
            <label>
              Reporting Hours/Week
              <Tooltip text={TOOLTIPS.reporting_hours_per_week} />
            </label>
            <input
              type="number"
              value={inputs.reporting_hours_per_week}
              onChange={handleChange('reporting_hours_per_week')}
              min="0"
              max="80"
            />
          </div>

          <div className="form-group">
            <label>
              Reporting Hourly Cost ($)
              <Tooltip text={TOOLTIPS.reporting_hourly_cost} />
            </label>
            <input
              type="number"
              value={inputs.reporting_hourly_cost}
              onChange={handleChange('reporting_hourly_cost')}
              min="0"
            />
          </div>

          <div className="form-group">
            <label>
              Contract Length (years)
              <Tooltip text={TOOLTIPS.contract_length_years} />
            </label>
            <input
              type="number"
              value={inputs.contract_length_years}
              onChange={handleChange('contract_length_years')}
              min="1"
              max="10"
            />
          </div>

          <div className="form-group">
            <label>
              Benefit Retention (%)
              <Tooltip text={TOOLTIPS.benefit_retention_pct} />
            </label>
            <input
              type="number"
              value={inputs.benefit_retention_pct}
              onChange={handleChange('benefit_retention_pct')}
              min="0"
              max="100"
            />
          </div>
        </div>
      )}

      <h2
        className="section-title collapsible"
        onClick={() => setShowImplementation(!showImplementation)}
      >
        <span className={`collapse-icon ${showImplementation ? 'expanded' : ''}`}>▶</span>
        Implementation & Contract
      </h2>

      {showImplementation && (
        <div className="form-grid">
          <div className="form-group">
            <label>
              Year 1 Implementation Cost ($)
              <Tooltip text={TOOLTIPS.implementation_cost} />
            </label>
            <input
              type="number"
              value={inputs.implementation_cost}
              onChange={handleChange('implementation_cost')}
              min="0"
              step="1000"
            />
          </div>
        </div>
      )}

      <h2
        className="section-title collapsible"
        onClick={() => setShowOrDashboard(!showOrDashboard)}
      >
        <span className={`collapse-icon ${showOrDashboard ? 'expanded' : ''}`}>▶</span>
        OR-Dashboard Settings (Optional)
      </h2>

      {showOrDashboard && (
        <div className="form-grid">
          <div className="form-group">
            <label>
              Compliance Doc Value ($/case)
              <Tooltip text={TOOLTIPS.compliance_documentation_value_per_case} />
            </label>
            <input
              type="number"
              value={inputs.compliance_documentation_value_per_case || ''}
              onChange={handleChange('compliance_documentation_value_per_case')}
              placeholder="15 (default)"
              min="0"
              max="50"
            />
          </div>
        </div>
      )}

      <h2
        className="section-title collapsible"
        onClick={() => setShowPricing(!showPricing)}
      >
        <span className={`collapse-icon ${showPricing ? 'expanded' : ''}`}>▶</span>
        Tier Pricing
      </h2>

      {showPricing && (
        <div className="form-grid">
          <div className="form-group">
            <label>
              Insights ($/OR/year)
              <Tooltip text={TOOLTIPS.insights_price_per_or} />
            </label>
            <input
              type="number"
              value={inputs.insights_price_per_or}
              onChange={handleChange('insights_price_per_or')}
              min="0"
              step="500"
            />
          </div>

          <div className="form-group">
            <label>
              OR-Dashboard Add-on ($/OR/year)
              <Tooltip text={TOOLTIPS.or_dashboard_price_per_or} />
            </label>
            <input
              type="number"
              value={inputs.or_dashboard_price_per_or}
              onChange={handleChange('or_dashboard_price_per_or')}
              min="0"
              step="500"
            />
          </div>

          <div className="form-group">
            <label>
              Day-of Boards Add-on ($/OR/year)
              <Tooltip text={TOOLTIPS.day_of_boards_price_per_or} />
            </label>
            <input
              type="number"
              value={inputs.day_of_boards_price_per_or}
              onChange={handleChange('day_of_boards_price_per_or')}
              min="0"
              step="500"
            />
          </div>
        </div>
      )}

      <div className="button-group">
        <button
          className="btn btn-primary"
          onClick={onCalculate}
          disabled={loading}
        >
          {loading && <span className="loading"></span>}
          Calculate ROI
        </button>
        <button
          className="btn btn-secondary"
          onClick={onAnalyze}
          disabled={loading}
        >
          {loading && <span className="loading"></span>}
          Full Analysis (AI)
        </button>
      </div>
    </div>
  )
}

export default InputForm
