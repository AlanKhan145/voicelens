import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import Chat from "./pages/Chat";
import Apps from "./pages/Apps";
import RecordingSession from "./pages/RecordingSession";
import TranscriptViewer from "./pages/TranscriptViewer";
import Search from "./pages/Search";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="chat" element={<Chat />} />
          <Route path="search" element={<Search />} />
          <Route path="apps" element={<Apps />} />
          <Route path="dashboard" element={<Navigate to="/" replace />} />
          <Route path="recording" element={<RecordingSession />} />
          <Route path="transcript/:sessionId" element={<TranscriptViewer />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
