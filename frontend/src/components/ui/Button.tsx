import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'tonal' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  icon,
  className,
  disabled,
  ...props
}) => {
  const baseStyles = 'inline-flex items-center justify-center font-medium rounded-full transition-all focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed select-none';

  const variants = {
    primary: 'bg-google-blue hover:bg-google-blueHover text-white shadow-sm focus:ring-google-blue dark:bg-dark-blue dark:hover:bg-blue-400 dark:text-dark-bg',
    secondary: 'bg-white dark:bg-dark-surface border border-google-border dark:border-dark-border text-google-text dark:text-dark-text hover:bg-gray-50 dark:hover:bg-dark-elevated focus:ring-google-blue',
    tonal: 'bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue hover:bg-blue-100 dark:hover:bg-blue-900/40 focus:ring-google-blue',
    danger: 'bg-google-red text-white hover:bg-red-700 focus:ring-google-red',
    ghost: 'text-google-subtext dark:text-dark-subtext hover:bg-gray-100 dark:hover:bg-dark-elevated focus:ring-google-blue',
  };

  const sizes = {
    sm: 'text-xs px-3 py-1.5 gap-1.5',
    md: 'text-sm px-4 py-2 gap-2',
    lg: 'text-base px-6 py-2.5 gap-2.5',
  };

  return (
    <button
      className={twMerge(clsx(baseStyles, variants[variant], sizes[size], className))}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? (
        <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-current" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
      ) : icon ? (
        <span className="flex-shrink-0">{icon}</span>
      ) : null}
      {children}
    </button>
  );
};
