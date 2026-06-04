import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { clinicalServiceWorkspaces } from "../config/clinical-services";
import type { GatewayCatalogEntry } from "../lib/api";
import { fetchCatalog } from "../lib/api";

export function DashboardPage() {
  const [catalog, setCatalog] = useState<GatewayCatalogEntry[]>([]);

  useEffect(() => {
    let cancelled = false;
    void fetchCatalog()
      .then((payload) => {
        if (!cancelled) {
          setCatalog(payload);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setCatalog([]);
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Clinical AI Services</p>
        <h2>Independent service workspaces</h2>
      </header>
      <div className="service-grid">
        {clinicalServiceWorkspaces.map((workspace) => (
          <Link key={workspace.key} className="service-card" to={workspace.route}>
            <div className="service-card-topline">
              <span>{catalog.find((item) => item.key === workspace.key)?.deployment_tier ?? workspace.deploymentTier}</span>
              <span>:{workspace.port}</span>
            </div>
            <h3>{workspace.label}</h3>
            <p>{catalog.find((item) => item.key === workspace.key)?.description ?? workspace.description}</p>
            <small>
              {(catalog.find((item) => item.key === workspace.key)?.api_interfaces ?? workspace.apiSurfaces).join(" • ")}
            </small>
          </Link>
        ))}
      </div>
    </section>
  );
}
