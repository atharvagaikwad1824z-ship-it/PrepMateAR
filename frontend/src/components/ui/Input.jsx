import { useId } from 'react'

export default function Input({ label, error, hint, id, className = '', ...rest }) {
  const autoId = useId()
  const inputId = id || autoId
  const messageId = error ? `${inputId}-error` : hint ? `${inputId}-hint` : undefined

  return (
    <div className={`field ${error ? 'field-invalid' : ''} ${className}`.trim()}>
      {label && <label htmlFor={inputId}>{label}</label>}
      <input id={inputId} aria-invalid={Boolean(error)} aria-describedby={messageId} {...rest} />
      {error ? (
        <p id={messageId} className="field-error">
          {error}
        </p>
      ) : hint ? (
        <p id={messageId} className="field-hint">
          {hint}
        </p>
      ) : null}
    </div>
  )
}