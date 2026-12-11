import "./MCPValidation.css";

const TOOL_DETAILS = {
  validate_python_code: {
    title: "Python Syntax Validation",
    icon: "🐍",
    description: (r) =>
      `${r.files_checked ?? 0} Python files checked`,
  },

  validate_database_schema: {
    title: "Database Schema Validation",
    icon: "🗄️",
    description: (r) =>
      `${r.entities ?? 0} entities · ${r.fields ?? 0} fields · ${r.relationships ?? 0} relationships`,
  },

  inspect_project_files: {
    title: "Project Structure Inspection",
    icon: "📁",
    description: (r) =>
      `${r.verified_files ?? 0}/${r.required_files ?? 0} essential files verified`,
  },

  validate_business_operations: {
    title: "Business Operations Validation",
    icon: "⚙️",
    description: (r) =>
      `${r.operations ?? 0} business operations checked`,
  },

  validate_backend_runtime: {
    title: "Backend Runtime Validation",
    icon: "🧪",
    description: (r) =>
      `${r.tests_passed ?? 0}/${r.tests_total ?? 0} tests passed · ${r.tests_failed ?? 0} failed · ${r.tests_skipped ?? 0} skipped`,
  },

  validate_frontend_build: {
    title: "Frontend Production Build",
    icon: "💻",
    description: (r) =>
      `${r.build_completed ? "Build successful" : "Build unsuccessful"} · ${r.build_files ?? 0} production files`,
  },

  verify_project_zip: {
    title: "ZIP Integrity Verification",
    icon: "📦",
    description: (r) =>
      `${r.files ?? 0} archived files · ${((r.zip_size ?? 0) / 1024).toFixed(2)} KB`,
  },
};

export default function MCPValidation({ report }) {
  if (!report) return null;

  const reports = Array.isArray(report.reports)
    ? report.reports
    : [];

  const executed = report.tools_executed ?? 0;
  const passed = report.tools_passed ?? 0;
  const failed = report.tools_failed ?? 0;

  const required = Object.keys(TOOL_DETAILS).length;

  const successful =
    report.passed === true &&
    passed === required &&
    executed === required &&
    failed === 0 &&
    reports.length === required &&
    Object.keys(TOOL_DETAILS).every(
      name => reports.some(
        item => item.tool === name && item.passed === true
      )
    );

  const percentage = Math.min(
    100,
    Math.max(0, (passed / required) * 100)
  );

  const backend = reports.find(
    item => item.tool === "validate_backend_runtime"
  );

  const frontend = reports.find(
    item => item.tool === "validate_frontend_build"
  );

  const seconds = value =>
    typeof value === "number"
      ? `${value.toFixed(2)} s`
      : "Not reported";

  const zipReport = reports.find(
    (item) => item.tool === "verify_project_zip"
  );

  const archiveHash = report.archive_sha256;

  const archiveBoundReports = reports.filter(
    item =>
      item.tool !== "verify_project_zip" &&
      item.passed === true &&
      item.validation_source === "verified_archive" &&
      item.archive_sha256 === archiveHash &&
      item.archive_policy === zipReport?.archive_policy
  );

  const archiveBound =
    successful &&
    typeof archiveHash === "string" &&
    /^[a-f0-9]{64}$/.test(archiveHash) &&
    zipReport?.source_consistent === true &&
    zipReport?.sha256 === archiveHash &&
    zipReport?.archive_policy === "4.2-archive-v1" &&
    archiveBoundReports.length === required - 1;

  return (
    <section className="mcp-panel">

      <div className="mcp-header">
        <div>
          <span className="mcp-eyebrow">
            MODEL CONTEXT PROTOCOL
          </span>

          <h2>MCP Project Validation</h2>

          <p>
            Automated static and runtime validation of
            generated applications through MCP.
          </p>
        </div>

        <span
          className={`mcp-status ${
            successful ? "mcp-pass" : "mcp-fail"
          }`}
        >
          {successful
            ? "✓ Validation Passed"
            : "✕ Validation Failed"}
        </span>
      </div>

      <div className="mcp-metrics">

        <div className="mcp-metric">
          <span>Tools Discovered</span>
          <strong>{report.tools_discovered ?? 0}</strong>
        </div>

        <div className="mcp-metric">
          <span>Tools Executed</span>
          <strong>{executed}</strong>
        </div>

        <div className="mcp-metric">
          <span>Passed</span>
          <strong className="mcp-green">{passed}</strong>
        </div>

        <div className="mcp-metric">
          <span>Failed</span>
          <strong className={failed ? "mcp-red" : ""}>
            {failed}
          </strong>
        </div>

      </div>

      <div className="mcp-progress-label">
        <span>Required validation checks passed</span>
        <strong>{percentage.toFixed(0)}%</strong>
      </div>

      <div className="mcp-progress">
        <div style={{ width: `${percentage}%` }} />
      </div>

      <div className="mcp-tools">

        {reports.map((item, index) => {
          const details = TOOL_DETAILS[item.tool] || {
            title: item.tool || "Validation Tool",
            icon: "🔍",
            description: () => "Validation completed",
          };

          const errors = [
            ...(Array.isArray(item.errors)
              ? item.errors : []),
            ...(Array.isArray(item.missing_files)
              ? item.missing_files : []),
          ];

          return (
            <div
              className="mcp-tool"
              key={`${item.tool}-${index}`}
            >
              <div className="mcp-tool-icon">
                {details.icon}
              </div>

              <div className="mcp-tool-content">

                <h3>{details.title}</h3>

                <p>{details.description(item)}</p>

                {errors.length > 0 && (
                  <ul className="mcp-errors">
                    {errors.map((error, i) => (
                      <li key={i}>
                        {typeof error === "string"
                          ? error
                          : JSON.stringify(error)}
                      </li>
                    ))}
                  </ul>
                )}

              </div>

              <span
                className={`mcp-tool-status ${
                  item.passed ? "mcp-pass" : "mcp-fail"
                }`}
              >
                {item.passed ? "✓ Passed" : "✕ Failed"}
              </span>
            </div>
          );
        })}

      </div>

      {(backend || frontend) && (
        <div className="mcp-runtime-section">

          <h3>Runtime Verification</h3>

          <p className="mcp-runtime-intro">
            Automated execution checks in temporary workspaces.
          </p>

          <div className="mcp-runtime-grid">

            {backend && (
              <article className="mcp-runtime-card">

                <div className="mcp-runtime-heading">
                  <h4>Backend Runtime</h4>
                  <span className={`mcp-tool-status ${
                    backend.passed ? "mcp-pass" : "mcp-fail"
                  }`}>
                    {backend.passed ? "Passed" : "Failed"}
                  </span>
                </div>

                <div className="mcp-runtime-value">
                  {backend.tests_passed ?? 0}/
                  {backend.tests_total ?? 0}
                </div>

                <p>Automated smoke tests passed</p>

                <div className="mcp-runtime-row">
                  <span>Failed tests</span>
                  <strong>{backend.tests_failed ?? 0}</strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Skipped tests</span>
                  <strong>{backend.tests_skipped ?? 0}</strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Validation duration</span>
                  <strong>
                    {seconds(backend.duration_seconds)}
                  </strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Execution timeout</span>
                  <strong>
                    {backend.execution?.timed_out === true
                      ? "Yes"
                      : backend.execution?.timed_out === false
                        ? "No"
                        : "Not reported"}
                  </strong>
                </div>

              </article>
            )}

            {frontend && (
              <article className="mcp-runtime-card">

                <div className="mcp-runtime-heading">
                  <h4>Frontend Production Build</h4>
                  <span className={`mcp-tool-status ${
                    frontend.passed ? "mcp-pass" : "mcp-fail"
                  }`}>
                    {frontend.passed ? "Passed" : "Failed"}
                  </span>
                </div>

                <div className="mcp-runtime-value">
                  {frontend.build_completed
                    ? "Successful"
                    : "Unsuccessful"}
                </div>

                <p>React production compilation</p>

                <div className="mcp-runtime-row">
                  <span>Dependencies</span>
                  <strong>
                    {frontend.dependencies_installed
                      ? "Installed"
                      : "Not installed"}
                  </strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Production files</span>
                  <strong>{frontend.build_files ?? 0}</strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Installation duration</span>
                  <strong>
                    {seconds(frontend.installation?.duration_seconds)}
                  </strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Build duration</span>
                  <strong>
                    {seconds(frontend.build?.duration_seconds)}
                  </strong>
                </div>

                <div className="mcp-runtime-row">
                  <span>Total validation duration</span>
                  <strong>
                    {seconds(frontend.duration_seconds)}
                  </strong>
                </div>

              </article>
            )}

          </div>

        </div>
      )}

      <div className="mcp-connection">

        <h3>Protocol Information</h3>

        <div>
          <span>Server</span>
          <strong>{report.server || "Unknown"}</strong>
        </div>

        <div>
          <span>Transport</span>
          <strong>
            {(report.transport || "Unknown").toUpperCase()}
          </strong>
        </div>

        <div>
          <span>Protocol Version</span>
          <strong>
            {report.protocol_version || "Unknown"}
          </strong>
        </div>

      </div>

      {zipReport?.sha256 && (
        <div className="mcp-integrity">

          <h3>Archive-Bound Validation — SHA-256</h3>

          <p>
            Validation results are linked to the verified
            project archive. The backend checks its
            fingerprint again before allowing download.
          </p>

          <div className="mcp-archive-details">

            <div className="mcp-archive-row">
              <span>Archive consistency</span>
              <strong>
                {zipReport.source_consistent === true
                  ? "Verified"
                  : "Not verified"}
              </strong>
            </div>

            <div className="mcp-archive-row">
              <span>Matching source files</span>
              <strong>
                {zipReport.matched_files ?? 0}/
                {zipReport.files ?? 0}
              </strong>
            </div>

            <div className="mcp-archive-row">
              <span>Archive-bound validation tools</span>
              <strong>
                {archiveBoundReports.length}/{required - 1}
              </strong>
            </div>

            <div className="mcp-archive-row">
              <span>Archive policy</span>
              <strong>
                {zipReport.archive_policy || "Not reported"}
              </strong>
            </div>

            <div className="mcp-archive-row">
              <span>Archive validation status</span>
              <strong
                className={
                  archiveBound
                    ? "mcp-archive-success"
                    : "mcp-archive-warning"
                }
              >
                {archiveBound
                  ? "Verified"
                  : "Not verified"}
              </strong>
            </div>

          </div>

          <code>{zipReport.sha256}</code>

        </div>
      )}

      <p className="mcp-disclaimer">
        MCP checks project structure, syntax, metadata,
        supported business operations, archive integrity,
        backend smoke tests and frontend compilation.
        Comprehensive functional testing, security review
        and human approval remain necessary before
        production deployment.
      </p>

    </section>
  );
}
