import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
}

export const Textarea: React.FC<TextareaProps> = ({
  label,
  error,
  className,
  id,
  rows = 3,
  ...props
}) => {
  const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, '-') : undefined);

  return (
    <div className="w-full">
      {label && (
        <label
          htmlFor={inputId}
          className="block text-xs font-medium text-google-subtext dark:text-dark-subtext mb-1.5"
        >
          {label}
        </label>
      )}
      <textarea
        id={inputId}
        rows={rows}
        className={twMerge(
          clsx(
            'w-full bg-google-surface dark:bg-dark-surface border rounded-xl p-3 text-sm transition-all focus:outline-none focus:ring-2 focus:ring-google-blue/30 focus:border-google-blue disabled:opacity-50 text-google-text dark:text-dark-text placeholder:text-gray-400 dark:placeholder:text-gray-500',
            error
              ? 'border-google-red focus:ring-google-red/30 focus:border-google-red'
              : 'border-google-border dark:border-dark-border',
            className
          )
        )}
        {...props}
      />
      {error && <p className="mt-1 text-xs text-google-red">{error}</p>}
    </div>
  );
};
