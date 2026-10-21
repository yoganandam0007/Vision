import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'blue' | 'green' | 'yellow' | 'red' | 'gray';
  size?: 'sm' | 'md';
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'gray',
  size = 'md',
  className,
  ...props
}) => {
  const variants = {
    blue: 'bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue border-transparent',
    green: 'bg-green-50 dark:bg-green-950/40 text-google-green border-green-200 dark:border-green-800',
    yellow: 'bg-amber-50 dark:bg-amber-950/40 text-google-yellow border-amber-200 dark:border-amber-800',
    red: 'bg-red-50 dark:bg-red-950/40 text-google-red border-red-200 dark:border-red-800',
    gray: 'bg-gray-100 dark:bg-dark-elevated text-google-subtext dark:text-dark-subtext border-google-border dark:border-dark-border',
  };

  const sizes = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs font-medium px-2.5 py-1',
  };

  return (
    <span
      className={twMerge(
        clsx(
          'inline-flex items-center gap-1 rounded-full border',
          variants[variant],
          sizes[size],
          className
        )
      )}
      {...props}
    >
      {children}
    </span>
  );
};
