import type { NavigationItem } from "../config/navigation";
import { navigate } from "../lib/routes";

interface SidebarProps {
  items: NavigationItem[];
  currentRoute: string;
}

export function Sidebar({ items, currentRoute }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <p className="eyebrow">NeuroEngine</p>
        <h1>Clinical AI Workspaces</h1>
        <p className="brand-copy">Isolated delivery lanes for development, testing, and monitoring.</p>
      </div>

      <nav className="menu">
        {items.map((item) =>
          item.type === "group" ? (
            <section className="menu-group" key={item.label}>
              <p className="menu-label">{item.label}</p>
              <div className="menu-list">
                {item.children?.map((child) => (
                  <button
                    className={child.route === currentRoute ? "menu-item active" : "menu-item"}
                    key={child.route}
                    onClick={() => navigate(child.route)}
                    type="button"
                  >
                    {child.label}
                  </button>
                ))}
              </div>
            </section>
          ) : (
            <button
              className={item.route === currentRoute ? "menu-item top-level active" : "menu-item top-level"}
              key={item.route}
              onClick={() => navigate(item.route)}
              type="button"
            >
              {item.label}
            </button>
          ),
        )}
      </nav>
    </aside>
  );
}
