import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  elevation?: 'flat' | 'raised' | 'outlined';
}

export const Card: React.FC<CardProps> = ({
  children,
  elevation = 'outlined',
  className,
  ...props
}) => {
  const styles = {
    flat: 'bg-google-surface dark:bg-dark-surface',
    raised: 'bg-google-surface dark:bg-dark-surface shadow-md dark:shadow-black/40',
    outlined: 'bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border',
  };

  return (
    <div
      className={twMerge(clsx('rounded-2xl p-5 transition-shadow duration-150', styles[elevation], className))}
      {...props}
    >
      {children}
    </div>
  );
};
