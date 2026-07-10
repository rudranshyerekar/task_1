import React from 'react';
import './FormControls.css';

export const Input = React.forwardRef(({ className = '', label, error, ...props }, ref) => {
  return (
    <div className="form-group">
      {label && <label className="form-label">{label}</label>}
      <input ref={ref} className={`form-control ${error ? 'error' : ''} ${className}`} {...props} />
      {error && <span className="form-error">{error}</span>}
    </div>
  );
});
Input.displayName = 'Input';

export const Select = React.forwardRef(({ className = '', label, error, children, ...props }, ref) => {
  return (
    <div className="form-group">
      {label && <label className="form-label">{label}</label>}
      <select ref={ref} className={`form-control ${error ? 'error' : ''} ${className}`} {...props}>
        {children}
      </select>
      {error && <span className="form-error">{error}</span>}
    </div>
  );
});
Select.displayName = 'Select';

export const Textarea = React.forwardRef(({ className = '', label, error, ...props }, ref) => {
  return (
    <div className="form-group">
      {label && <label className="form-label">{label}</label>}
      <textarea ref={ref} className={`form-control ${error ? 'error' : ''} ${className}`} {...props} />
      {error && <span className="form-error">{error}</span>}
    </div>
  );
});
Textarea.displayName = 'Textarea';
