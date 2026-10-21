import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface TabItem {
  id: string;
  label: string;
  icon?: React.ReactNode;
  badge?: string | number;
}

export interface TabsProps {
  tabs: TabItem[];
  activeTab: string;
  onChange: (tabId: string) => void;
  className?: string;
}

export const Tabs: React.FC<TabsProps> = ({ tabs, activeTab, onChange, className }) => {
  return (
    <div className={twMerge('flex border-b border-google-border dark:border-dark-border gap-1 overflow-x-auto', className)}>
      {tabs.map((tab) => {
        const isActive = tab.id === activeTab;
        return (
          <button
            key={tab.id}
            onClick={() => onChange(tab.id)}
            className={clsx(
              'flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-all whitespace-nowrap select-none',
              isActive
                ? 'border-google-blue text-google-blue dark:border-dark-blue dark:text-dark-blue'
                : 'border-transparent text-google-subtext dark:text-dark-subtext hover:text-google-text dark:hover:text-dark-text hover:border-gray-300 dark:hover:border-gray-600'
            )}
          >
            {tab.icon && <span className="w-4 h-4">{tab.icon}</span>}
            <span>{tab.label}</span>
            {tab.badge !== undefined && (
              <span className="ml-1 px-1.5 py-0.5 text-xs rounded-full bg-gray-100 dark:bg-dark-elevated text-google-subtext dark:text-dark-subtext">
                {tab.badge}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
};
