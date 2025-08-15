'use client';

import Link from 'next/link';
import { PlusIcon, FolderIcon, ClockIcon } from '@heroicons/react/24/outline';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-semibold text-gray-900">
                Branching Tutor AI
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/tasks/new" className="btn-primary">
                <PlusIcon className="w-4 h-4 mr-2" />
                New Task
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Break Down Complex Goals into Manageable Steps
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Create task hierarchies with independent contexts, track progress with keyframes, 
            and never lose important information with our AI-powered learning assistant.
          </p>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <div className="card p-6 text-center">
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <PlusIcon className="w-6 h-6 text-primary-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Create New Task</h3>
            <p className="text-gray-600 mb-4">
              Start with a goal and let AI break it down into manageable subtasks.
            </p>
            <Link href="/tasks/new" className="btn-primary">
              Get Started
            </Link>
          </div>

          <div className="card p-6 text-center">
            <div className="w-12 h-12 bg-secondary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <FolderIcon className="w-6 h-6 text-secondary-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Browse Tasks</h3>
            <p className="text-gray-600 mb-4">
              View and continue working on your existing tasks and projects.
            </p>
            <Link href="/tasks" className="btn-secondary">
              View Tasks
            </Link>
          </div>

          <div className="card p-6 text-center">
            <div className="w-12 h-12 bg-success-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <ClockIcon className="w-6 h-6 text-success-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Recent Activity</h3>
            <p className="text-gray-600 mb-4">
              Check your recent conversations and completed milestones.
            </p>
            <Link href="/activity" className="btn-outline">
              View Activity
            </Link>
          </div>
        </div>

        {/* Features Overview */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-6">Key Features</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-2">Task Decomposition</h4>
              <p className="text-gray-600">
                AI automatically breaks down complex goals into hierarchical task trees with 
                dependencies and clear success criteria.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-2">Independent Contexts</h4>
              <p className="text-gray-600">
                Each subtask maintains its own context with facts, materials, checkpoints, 
                and conversation history for focused learning.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-2">Keyframe Navigation</h4>
              <p className="text-gray-600">
                Automatically generated summaries and decision points create a timeline 
                you can easily navigate and review.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-2">Anti-Hallucination</h4>
              <p className="text-gray-600">
                Context-constrained AI responses with fact-checking and source validation 
                to ensure accurate guidance.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
