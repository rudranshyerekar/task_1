import React from 'react';
import './Button.css';

/**
 * Premium Button Component
 * Available variants: primary (default), secondary, ghost
 * Available sizes: default, sm, lg, icon
 */
export const Button = React.forwardRef(({ 
  children, 
  variant = 'primary', 
  size = 'default', 
  className = '', 
  ...props 
}, ref) => {
  
  const baseClass = 'btn';
  const variantClass = variant ? `btn-${variant}` : '';
  const sizeClass = size !== 'default' ? `btn-${size}` : '';
  
  const finalClass = `${baseClass} ${variantClass} ${sizeClass} ${className}`.trim();

  return (
    <button 
      ref={ref}
      className={finalClass} 
      {...props}
    >
      {children}
    </button>
  );
});

Button.displayName = 'Button';
