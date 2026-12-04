import { useEffect, useRef, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  Activity,
  AppWindow,
  BookOpen,
  BriefcaseBusiness,
  Crosshair,
  FileSearch,
  FileStack,
  FlaskConical,
  GitBranch,
  Globe,
  Inbox,
  Activity as ActivityIcon,
  BadgeCheck,
  Bot,
  Boxes,
  LayoutDashboard,
  Menu,
  Moon,
  PlugZap,
  RotateCw,
  ScanSearch,
  Search,
  Send,
  Settings,
  ShieldCheck,
  Sprout,
  Sun,
  Telescope,
  TrendingUp,
  Wallet,
  X,
} from "lucide-react";
import { api, errorMessage } from "../api/client";
import { useApi } from "../api/useApi";
import { CultivationHud } from "../features/cultivation/CultivationHud";
import { WorkbenchSidebarAction } from "../features/applications/WorkbenchSidebarAction";
import { useTheme } from "./Theme";
import { CommandPalette } from "./CommandPalette";
import { useToast } from "./Toast";
import type { Health, ProjectDetail, ProjectGitLink } from "../types/api";
import { StephaniePanelProvider, contextForMissionProject, useStephaniePanel } from "../features/stephanie/StephaniePanel";

// MC-WEBSITES-CULTIVATION-01: the floating Cultivation HUD is disabled by
// default because it obstructs other content. The Cultivation page and its
// sidebar entry are unaffected. Set to true to re-enable the floating widget.
const CULTIVATION_HUD_ENABLED = false;

const navigation = [
  {
    caption: "Workspace",
    items: [
      { to: "/", label: "Today", icon: LayoutDashboard, end: true },
      { to: "/inbox", label: "Inbox", icon: Inbox },
      { to: "/review-studio", label: "Review Studio", icon: FileStack },
      { to: "/search", label: "Search", icon: Search },
      { to: "/books", label: "Books", icon: BookOpen },
      { to: "/fiction-books", label: "Fiction Books", icon: BookOpen },
      { to: "/publishing", label: "Publishing", icon: Send },
      { to: "/projects", label: "Projects", icon: Crosshair },
      { to: "/websites", label: "Websites", icon: Globe },
      { to: "/activity", label: "Activity", icon: Activity },
      { to: "/improvement", label: "Improvement", icon: TrendingUp },
      { to: "/harness", label: "Harness", icon: ActivityIcon },
      { to: "/tests", label: "Tests", icon: FlaskConical },
      { to: "/cultivation", label: "Cultivation", icon: Sprout },
      { to: "/scripts", label: "Scripts", icon: Moon },
    ],
  },
  {
    caption: "Engines",
    items: [
      { to: "/next", label: "Next", icon: Telescope },
      { to: "/work", label: "Work", icon: BriefcaseBusiness },
      { to: "/cocoder", label: "CoCoder", icon: ShieldCheck },
      { to: "/check", label: "Check", icon: BadgeCheck },
      { to: "/writer", label: "Writer", icon: FileSearch },
      { to: "/inspect", label: "Inspect", icon: ScanSearch },
      { to: "/workflows", label: "Experiments", icon: GitBranch },
    ],
  },
  {
    caption: "System",
    items: [
      { to: "/applications", label: "Applications", icon: AppWindow },
      { to: "/explorer", label: "Application Explorer", icon: Boxes },
      { to: "/integrations", label: "Integrations", icon: PlugZap },
      { to: "/cost", label: "Cost", icon: Wallet },
      { to: "/rein", label: "REIN", icon: ShieldCheck },
      { to: "/settings", label: "Settings", icon: Settings },
    ],
  },
];

export function Layout() {
  return <StephaniePanelProvider><LayoutContent /></StephaniePanelProvider>;
}

function LayoutContent() {
  const location = useLocation();
  const { openStephanie, closeStephanie, updateStephanieContext } = useStephaniePanel();
  const projectId = location.pathname.match(/^\/projects\/([^/]+)/)?.[1] ?? null;
  const project = useApi<ProjectDetail>(projectId ? `/api/projects/${encodeURIComponent(projectId)}` : null);
  const gitLinks = useApi<ProjectGitLink[]>(projectId ? `/api/projects/${encodeURIComponent(projectId)}/git-links` : null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const { theme, toggle } = useTheme();
  const health = useApi<Health>("/api/health", { pollMs: 30000 });
  const toast = useToast();
  const [restarting, setRestarting] = useState(false);
  const restartTimer = useRef<number | null>(null);

  function stopRestartPoll() {
    if (restartTimer.current !== null) {
      window.clearInterval(restartTimer.current);
      restartTimer.current = null;
    }
  }

  async function handleRestart() {
    if (
      !window.confirm(
        "Restart Mission Control?\n\nThe backend will restart and this panel will reconnect automatically.",
      )
    ) {
      return;
    }
    setRestarting(true);
    stopRestartPoll();
    try {
      await api.post("/api/restart");
    } catch (caught) {
      setRestarting(false);
      toast.push("error", "Restart failed", errorMessage(caught));
      return;
    }
    let attempts = 0;
    restartTimer.current = window.setInterval(async () => {
      attempts += 1;
      try {
        const observed = await api.get<Health>("/api/health");
        if (observed && observed.status === "ok") {
          stopRestartPoll();
          setRestarting(false);
          toast.push("success", "Mission Control restarted");
          return;
        }
      } catch {
        // Keep polling until the replacement backend answers.
      }
      if (attempts >= 60) {
        stopRestartPoll();
        setRestarting(false);
        toast.push(
          "error",
          "Restart timed out",
          "The backend did not come back online. Start it again with `mission`.",
        );
      }
    }, 1000);
  }

  useEffect(() => {
    setMenuOpen(false);
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [location.pathname]);

  useEffect(() => {
    // Closing on route changes prevents a previously attached repository from
    // remaining visible while a different project is loading.
    closeStephanie();
  }, [location.pathname, closeStephanie]);

  useEffect(() => {
    if (!projectId || !project.data || project.data.id !== projectId) {
      updateStephanieContext(null);
      return;
    }
    updateStephanieContext(contextForMissionProject(project.data, gitLinks.data ?? []));
  }, [projectId, project.data, gitLinks.data, updateStephanieContext]);

  function openCurrentStephanie() {
    if (projectId && project.data?.id === projectId) {
      openStephanie(contextForMissionProject(project.data, gitLinks.data ?? []));
    } else {
      openStephanie(null);
    }
  }

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen((current) => !current);
      }
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, []);

  const online = Boolean(health.data && health.data.status === "ok");

  return (
    <div className={`app-shell ${menuOpen ? "menu-open" : ""}`}>
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>
      <aside className="sidebar" aria-label="Primary navigation">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <Crosshair size={21} strokeWidth={1.7} />
          </div>
          <div className="brand-copy">
            <strong>Mission Control</strong>
            <span>Applied AI workspace</span>
          </div>
          <button className="icon-button" onClick={openCurrentStephanie} aria-label="Open Stephanie contextual assistant" title="Open Stephanie">
            <Bot size={17} />
          </button>
          <button
            className="icon-button mobile-only"
            aria-label="Close navigation"
            onClick={() => setMenuOpen(false)}
          >
            <X size={18} />
          </button>
        </div>

        <button className="command-trigger" onClick={() => setPaletteOpen(true)}>
          <Search size={15} />
          <span>Search or command</span>
          <kbd>Ctrl K</kbd>
        </button>

        <nav className="nav">
          {navigation.map((group) => (
            <div className="nav-group" key={group.caption}>
              <span className="nav-caption">{group.caption}</span>
              {group.caption === "Engines" ? <WorkbenchSidebarAction /> : null}
              {group.items.map(({ to, label, icon: Icon, end }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={end}
                  className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
                >
                  <Icon size={16} strokeWidth={1.8} aria-hidden="true" />
                  <span>{label}</span>
                </NavLink>
              ))}
            </div>
          ))}
        </nav>

        <div className="sidebar-foot">
          <div className="system-row">
            <span className={`status-dot status-${online ? "running" : "unavailable"}`} />
            <span>{online ? "Local system online" : "Backend unreachable"}</span>
          </div>
          <div className="system-meta">
            <span>{health.data ? `v${health.data.version}` : "No connection"}</span>
            <span>{health.data?.ai_enabled ? "AI advisory on" : "AI advisory off"}</span>
          </div>
          <button className="theme-toggle" onClick={toggle} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}>
            {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
            {theme === "dark" ? "Light theme" : "Dark theme"}
          </button>
          <button
            className="button button-danger button-small"
            disabled={restarting}
            onClick={handleRestart}
            aria-label="Restart Mission Control"
          >
            <RotateCw size={14} aria-hidden="true" />
            <span>{restarting ? "Reconnecting…" : "Restart"}</span>
          </button>
        </div>
      </aside>

      <div className="mobile-bar">
        <button className="icon-button" onClick={() => setMenuOpen(true)} aria-label="Open navigation">
          <Menu size={19} />
        </button>
        <span className="mobile-brand">Mission Control</span>
        <button className="icon-button" onClick={openCurrentStephanie} aria-label="Open Stephanie contextual assistant"><Bot size={18} /></button>
        <button className="icon-button" onClick={() => setPaletteOpen(true)} aria-label="Search or command">
          <Search size={18} />
        </button>
        <span className={`status-dot status-${online ? "running" : "unavailable"}`} aria-hidden="true" />
      </div>

      <main className="main-content" id="main-content">
        {CULTIVATION_HUD_ENABLED ? <CultivationHud /> : null}
        <Outlet />
      </main>
      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}
