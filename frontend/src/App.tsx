import { Navigate, Route, Routes } from "react-router-dom";
import type { ReactElement } from "react";
import { useThemeStore } from "./stores/themeStore";
import { useAuthStore } from "./stores/authStore";
import { AppLayout } from "./layouts/AppLayout";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { ApprovalCenterPage } from "./pages/ApprovalCenterPage";
import { DashboardPage } from "./pages/DashboardPage";
import { JobDetailsPage } from "./pages/JobDetailsPage";
import { JobDiscoveryPage } from "./pages/JobDiscoveryPage";
import { LandingPage } from "./pages/LandingPage";
import { LinkedInDMPage } from "./pages/LinkedInDMPage";
import { LoginPage } from "./pages/LoginPage";
import { OutreachPage } from "./pages/OutreachPage";
import { ResumePage } from "./pages/ResumePage";
import { SettingsPage } from "./pages/SettingsPage";
import { WizardPage } from "./pages/WizardPage";

function Protected({ children }: { children: ReactElement }) {
  const token = useAuthStore((state) => state.accessToken);
  return token ? children : <Navigate to="/login" replace />;
}

export default function App() {
  const theme = useThemeStore((state) => state.theme);
  return (
    <div className={theme}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/app"
          element={
            <Protected>
              <AppLayout />
            </Protected>
          }
        >
          <Route index element={<DashboardPage />} />
          <Route path="wizard" element={<WizardPage />} />
          <Route path="resume" element={<ResumePage />} />
          <Route path="jobs" element={<JobDiscoveryPage />} />
          <Route path="jobs/:jobId" element={<JobDetailsPage />} />
          <Route path="outreach" element={<OutreachPage />} />
          <Route path="linkedin-dms" element={<LinkedInDMPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="approvals" element={<ApprovalCenterPage />} />
          <Route path="settings" element={<SettingsPage />} />
        </Route>
      </Routes>
    </div>
  );
}
