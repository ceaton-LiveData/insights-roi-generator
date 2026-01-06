import { useState } from 'react'

function Tooltip({ text }) {
  const [isVisible, setIsVisible] = useState(false)

  return (
    <span className="tooltip-container">
      <span
        className="tooltip-icon"
        onMouseEnter={() => setIsVisible(true)}
        onMouseLeave={() => setIsVisible(false)}
        onClick={() => setIsVisible(!isVisible)}
      >
        i
      </span>
      {isVisible && (
        <span className="tooltip-content">
          {text}
        </span>
      )}
    </span>
  )
}

export default Tooltip
