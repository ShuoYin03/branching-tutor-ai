import { TaskProvider } from '../store/TaskStore';
import { Toaster } from 'react-hot-toast';
import '../styles/globals.css';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <TaskProvider>
          <main className="min-h-screen bg-gray-50">
            {children}
          </main>
          <Toaster position="top-right" />
        </TaskProvider>
      </body>
    </html>
  );
}
