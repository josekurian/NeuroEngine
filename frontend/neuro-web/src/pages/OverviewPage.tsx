import { useEffect, useState } from "react";

import { fetchCatalog, fetchInterfaces, fetchLaneSummary } from "../lib/api";

export function OverviewPage() {
  const [serviceCount, setServiceCount] = useState<number>(0);
  const [gatewayPort, setGatewayPort] = useState<number>(8052);
  const [testingCoverage, setTestingCoverage] = useState<number>(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [catalog, interfaces, testing] = await Promise.all([
          fetchCatalog(),
          fetchInterfaces(),
          fetchLaneSummary("testing"),
        ]);
        if (cancelled) {
          return;
        }
        setServiceCount(catalog.length);
        setGatewayPort(interfaces.gateway_port);
        setTestingCoverage(testing.services.length);
      } catch {
        if (!cancelled) {
          setServiceCount(7);
          setGatewayPort(8052);
          setTestingCoverage(0);
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section className="page">
      <div className="hero-card">
        <p className="eyebrow">Platform Surface</p>
        <h2>Clinical AI services organized as separate operational workspaces</h2>
        <p>
          Every clinical service has its own route, ownership boundary, development tab, testing
          tab, and monitoring tab. Gateway and backend services are mapped to fixed ports from
          8051 through 8070 to avoid local conflicts.
        </p>
      </div>
      <div className="stats-grid">
        <article className="stat-card">
          <span>{serviceCount}</span>
          <p>Clinical AI services</p>
        </article>
        <article className="stat-card">
          <span>{gatewayPort}</span>
          <p>Active gateway port</p>
        </article>
        <article className="stat-card">
          <span>{testingCoverage}</span>
          <p>Services currently exposed in the testing lane</p>
        </article>
      </div>
    </section>
  );
}
