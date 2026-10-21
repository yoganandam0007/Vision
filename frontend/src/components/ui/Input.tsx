import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: React.ReactNode;
}

export const Input: React.FC<InputProps> = ({
  label,
  error,
  icon,
  className,
  id,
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
      <div className="relative flex items-center">
        {icon && (
          <div className="absolute left-3.5 pointer-events-none text-google-subtext dark:text-dark-subtext">
            {icon}
          </div>
        )}
        <input
          id={inputId}
          className={twMerge(
            clsx(
              'w-full bg-google-surface dark:bg-dark-surface border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-google-blue/30 focus:border-google-blue disabled:opacity-50 text-google-text dark:text-dark-text placeholder:text-gray-400 dark:placeholder:text-gray-500',
              icon ? 'pl-10 pr-3.5 py-2.5' : 'px-3.5 py-2.5',
              error
                ? 'border-google-red focus:ring-google-red/30 focus:border-google-red'
                : 'border-google-border dark:border-dark-border',
              className
            )
          )}
          {...props}
        />
      </div>
      {error && <p className="mt-1 text-xs text-google-red">{error}</p>}
    </div>
  );
};
