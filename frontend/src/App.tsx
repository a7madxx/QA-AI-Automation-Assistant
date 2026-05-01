import { MainLayout } from "./components/layout/MainLayout";
import { DashboardPage } from "./pages/DashboardPage";
import { MCPPage } from "./pages/MCPPage";
import { ModelsPage } from "./pages/ModelsPage";
import { usePlatformStore } from "./state/platformStore";

export function App() {
  const currentPage = usePlatformStore((state) => state.currentPage);

  const page = currentPage === "Models"
    ? <ModelsPage />
    : currentPage === "MCP"
      ? <MCPPage />
      : <DashboardPage />;

  return (
    <MainLayout>
      {page}
    </MainLayout>
  );
}
