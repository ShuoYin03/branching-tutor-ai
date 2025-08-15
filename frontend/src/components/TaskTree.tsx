'use client';

import { useState } from 'react';
import { ChevronRightIcon, ChevronDownIcon } from '@heroicons/react/24/outline';
import { TaskNode, NodeStatus } from '../types';
import { useTask } from '../store/TaskStore';
import clsx from 'clsx';

interface TaskTreeProps {
  nodes: TaskNode[];
  onNodeSelect: (node: TaskNode) => void;
}

interface TreeNodeProps {
  node: TaskNode;
  level: number;
  onSelect: (node: TaskNode) => void;
  isSelected: boolean;
  children?: TaskNode[];
}

const TreeNode = ({ node, level, onSelect, isSelected, children }: TreeNodeProps) => {
  const [isExpanded, setIsExpanded] = useState(true);
  const hasChildren = children && children.length > 0;

  const getStatusColor = (status: NodeStatus) => {
    switch (status) {
      case NodeStatus.COMPLETED:
        return 'text-success-600 bg-success-50 border-success-200';
      case NodeStatus.IN_PROGRESS:
        return 'text-primary-600 bg-primary-50 border-primary-200';
      case NodeStatus.BLOCKED:
        return 'text-error-600 bg-error-50 border-error-200';
      default:
        return 'text-secondary-600 bg-white border-secondary-200';
    }
  };

  return (
    <div className="select-none">
      <div
        className={clsx(
          'flex items-center p-2 rounded-lg cursor-pointer border transition-colors duration-200',
          getStatusColor(node.status),
          isSelected && 'ring-2 ring-primary-500 ring-offset-1',
          `ml-${level * 4}`
        )}
        onClick={() => onSelect(node)}
      >
        {hasChildren && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsExpanded(!isExpanded);
            }}
            className="mr-2 p-1 hover:bg-secondary-100 rounded"
          >
            {isExpanded ? (
              <ChevronDownIcon className="w-4 h-4" />
            ) : (
              <ChevronRightIcon className="w-4 h-4" />
            )}
          </button>
        )}
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between">
            <h4 className="text-sm font-medium truncate">{node.title}</h4>
            <span className="text-xs px-2 py-1 rounded-full bg-white/50">
              {node.status.replace('_', ' ')}
            </span>
          </div>
          {node.estimated_duration && (
            <p className="text-xs text-secondary-500">
              Est. {node.estimated_duration}min
            </p>
          )}
        </div>
      </div>

      {hasChildren && isExpanded && (
        <div className="mt-1 space-y-1">
          {children!.map((child) => (
            <TreeNode
              key={child.id}
              node={child}
              level={level + 1}
              onSelect={onSelect}
              isSelected={false}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export const TaskTree = ({ nodes, onNodeSelect }: TaskTreeProps) => {
  const { currentNode } = useTask();

  // Build tree structure
  const buildTree = (nodes: TaskNode[]): TaskNode[] => {
    const nodeMap = new Map(nodes.map(node => [node.id, { ...node, children: [] as TaskNode[] }]));
    const rootNodes: TaskNode[] = [];

    nodes.forEach(node => {
      const nodeWithChildren = nodeMap.get(node.id)!;
      if (node.parent_id) {
        const parent = nodeMap.get(node.parent_id);
        if (parent) {
          (parent as any).children.push(nodeWithChildren);
        }
      } else {
        rootNodes.push(nodeWithChildren);
      }
    });

    return rootNodes;
  };

  const tree = buildTree(nodes);

  return (
    <div className="space-y-2">
      {tree.map((node) => (
        <TreeNode
          key={node.id}
          node={node}
          level={0}
          onSelect={onNodeSelect}
          isSelected={currentNode?.id === node.id}
          children={(node as any).children}
        />
      ))}
    </div>
  );
};
