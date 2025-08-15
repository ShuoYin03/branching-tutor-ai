'use client';

import { createContext, useContext, ReactNode } from 'react';
import { create } from 'zustand';
import { devtools } from 'zustand/middleware';
import { Task, TaskNode, TaskStatus, NodeStatus } from '../types';

interface TaskState {
  // Current state
  currentTask: Task | null;
  currentNode: TaskNode | null;
  tasks: Task[];
  
  // UI state
  sidebarOpen: boolean;
  taskTreeExpanded: boolean;
  contextPanelOpen: boolean;
  
  // Actions
  setCurrentTask: (task: Task | null) => void;
  setCurrentNode: (node: TaskNode | null) => void;
  setTasks: (tasks: Task[]) => void;
  updateTaskStatus: (taskId: string, status: TaskStatus) => void;
  updateNodeStatus: (nodeId: string, status: NodeStatus) => void;
  
  // UI actions
  toggleSidebar: () => void;
  toggleTaskTree: () => void;
  toggleContextPanel: () => void;
}

export const useTaskStore = create<TaskState>()(
  devtools(
    (set, get) => ({
      // Initial state
      currentTask: null,
      currentNode: null,
      tasks: [],
      sidebarOpen: true,
      taskTreeExpanded: true,
      contextPanelOpen: true,

      // Actions
      setCurrentTask: (task) => set({ currentTask: task }),
      setCurrentNode: (node) => set({ currentNode: node }),
      setTasks: (tasks) => set({ tasks }),
      
      updateTaskStatus: (taskId, status) =>
        set((state) => ({
          tasks: state.tasks.map((task) =>
            task.id === taskId ? { ...task, status } : task
          ),
          currentTask:
            state.currentTask?.id === taskId
              ? { ...state.currentTask, status }
              : state.currentTask,
        })),
      
      updateNodeStatus: (nodeId, status) =>
        set((state) => ({
          currentNode:
            state.currentNode?.id === nodeId
              ? { ...state.currentNode, status }
              : state.currentNode,
        })),

      // UI actions
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
      toggleTaskTree: () => set((state) => ({ taskTreeExpanded: !state.taskTreeExpanded })),
      toggleContextPanel: () => set((state) => ({ contextPanelOpen: !state.contextPanelOpen })),
    }),
    {
      name: 'task-store',
    }
  )
);

// Context for providing the store
const TaskContext = createContext<typeof useTaskStore | null>(null);

export const TaskProvider = ({ children }: { children: ReactNode }) => {
  return (
    <TaskContext.Provider value={useTaskStore}>
      {children}
    </TaskContext.Provider>
  );
};

export const useTask = () => {
  const storeHook = useContext(TaskContext);
  if (!storeHook) {
    throw new Error('useTask must be used within TaskProvider');
  }
  return storeHook();
};
