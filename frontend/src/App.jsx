import ApplicationSpecification from "./ApplicationSpecification";
import MCPValidation from "./MCPValidation";
import WorkflowPipeline from "./WorkflowPipeline";
import { useState } from "react";
import "./App.css";

/* =========================================================
   WORKFLOW STEPS
========================================================= */

const workflowSteps = [
  {
    id: "requirements",
    title: "Requirements",
    icon: "📋",
  },
  {
    id: "planning",
    title: "Planning",
    icon: "📝",
  },
  {
    id: "architecture",
    title: "Architecture",
    icon: "🏗️",
  },
  {
    id: "tech_stack",
    title: "Tech Stack",
    icon: "⚙️",
  },
  {
    id: "database",
    title: "Database",
    icon: "🗄️",
  },
  {
    id: "roadmap",
    title: "Roadmap",
    icon: "🗺️",
  },
];

/* =========================================================
   SAFE VALUE FORMATTER
========================================================= */

function displayValue(value) {
  if (value === null || value === undefined) {
    return "Not specified";
  }

  if (typeof value === "string") {
    return value;
  }

  if (typeof value === "number" || typeof value === "boolean") {
    return String(value);
  }

  if (Array.isArray(value)) {
    return value
      .map((item) => displayValue(item))
      .join(", ");
  }

  if (typeof value === "object") {
    return Object.entries(value)
      .map(
        ([key, val]) =>
          `${formatKey(key)}: ${displayValue(val)}`
      )
      .join(" • ");
  }

  return String(value);
}

function formatKey(key) {
  return String(key)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

/* =========================================================
   MAIN APP
========================================================= */

function App() {
  const [projectIdea, setProjectIdea] = useState("");
  const [activeTab, setActiveTab] = useState("requirements");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  /* =======================================================
     GENERATE BLUEPRINT
  ======================================================= */

  const generateBlueprint = async () => {
    if (!projectIdea.trim()) {
      setError("Please describe your software project first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8001/sdlc/generate",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            project_idea: projectIdea,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Failed to generate the application."
        );
      }

      console.log("SDLC RESPONSE:", data);

      setResult(data);
      setActiveTab("requirements");
    } catch (err) {
      console.error("SDLC ERROR:", err);

      setError(
        err.message ||
          "Unable to connect to the backend. Make sure FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  /* =======================================================
     GET ACTIVE DATA
  ======================================================= */

  const getActiveData = () => {
    if (!result) {
      return null;
    }

    if (activeTab === "requirements") {
      return result.requirements;
    }

    if (activeTab === "planning") {
      return result.plan;
    }

    if (activeTab === "architecture") {
      return result.architecture;
    }

    if (activeTab === "tech_stack") {
      return result.tech_stack;
    }

    if (activeTab === "database") {
      return result.database_design;
    }

    if (activeTab === "roadmap") {
      return result.roadmap;
    }

    return null;
  };

  const activeData = getActiveData();

  /* =========================================================
     RENDER
  ========================================================= */

  return (
    <div className="app">

      {/* Background */}
      <div className="background-grid"></div>
      <div className="glow glow-one"></div>
      <div className="glow glow-two"></div>

      {/* =====================================================
          HEADER
      ===================================================== */}

      <header className="header">

        <div className="brand">

          <div className="brand-mark">
            <span>AI</span>
          </div>

          <div>
            <h1>Enterprise SDLC</h1>
            <p>AI Software Engineering Platform · V4.2</p>
          </div>

        </div>

        <div className="header-status">
          <span className="status-dot"></span>
          System Online
        </div>

      </header>

      {/* GENERATED PROJECT DOWNLOAD */}

      {result?.application_spec && (
        <ApplicationSpecification
          specification={result.application_spec}
        />
      )}

      {/* MCP PROJECT VALIDATION */}

      {result?.mcp_validation && (
        <MCPValidation
          report={result.mcp_validation}
        />
      )}

      {/* VERIFIED PROJECT DOWNLOAD */}

      {result?.mcp_validation?.passed === true &&
        result?.generated_project &&
        result?.download_url && (
        <section
          style={{
            position: "relative",
            zIndex: 2,
            maxWidth: "1400px",
            margin: "24px auto",
            padding: "28px",
            border: "1px solid rgba(34,197,94,0.35)",
            borderRadius: "18px",
            background: "rgba(15,23,42,0.95)",
            color: "#ffffff",
            boxShadow: "0 8px 32px rgba(0,0,0,0.15)"
          }}
        >
          <div
            style={{
              color: "#4ade80",
              fontSize: "13px",
              fontWeight: 700,
              letterSpacing: "2px"
            }}
          >
            PROJECT GENERATION COMPLETE
          </div>

          <h2 style={{ margin: "12px 0" }}>
            Your Project Is Ready
          </h2>

          <p style={{ color: "#94a3b8" }}>
            Your functional application source code
            has been generated and packaged successfully.
          </p>

          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: "24px",
              margin: "24px 0"
            }}
          >
            <div>
              <small style={{ color: "#94a3b8" }}>
                PROJECT NAME
              </small>
              <h3>
                {result.generated_project.project_name}
              </h3>
            </div>

            <div>
              <small style={{ color: "#94a3b8" }}>
                GENERATED FILES
              </small>
              <h3>
                {result.generated_project.file_count}
              </h3>
            </div>

            <div>
              <small style={{ color: "#94a3b8" }}>
                ZIP SIZE
              </small>
              <h3>
                {(
                  (result.generated_project.zip_size || 0)
                  / 1024
                ).toFixed(2)} KB
              </h3>
            </div>

            <div>
              <small style={{ color: "#94a3b8" }}>
                IMPLEMENTED STACK
              </small>
              <h3>React + FastAPI + SQLite</h3>
            </div>
          </div>

          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: "12px",
              marginBottom: "24px"
            }}
          >
            {[
              "Frontend",
              "Backend",
              "Database",
              "API Endpoints",
              "Automated Tests",
              "Setup Instructions"
            ].map((item) => (
              <span
                key={item}
                style={{
                  padding: "8px 14px",
                  borderRadius: "8px",
                  background: "rgba(34,197,94,0.1)",
                  color: "#86efac",
                  fontSize: "13px"
                }}
              >
                ✓ {item}
              </span>
            ))}
          </div>

          <a
            href={
              "http://127.0.0.1:8001"
              + result.download_url
            }
            style={{
              display: "inline-block",
              padding: "16px 28px",
              borderRadius: "12px",
              background: "#2563eb",
              color: "#ffffff",
              fontWeight: 700,
              textDecoration: "none",
              cursor: "pointer"
            }}
          >
            ↓ Download Project (.ZIP)
          </a>

          <p
            style={{
              color: "#94a3b8",
              fontSize: "12px",
              marginTop: "16px"
            }}
          >
            Functional application prototype with generated business operations. Extract the ZIP
            and follow README.md to run the application.
            Advanced business features may require
            additional implementation.
          </p>
        </section>
      )}



      <main>

        {/* ===================================================
            HERO
        =================================================== */}

        <section className="hero">

          <div className="eyebrow">
            <span>✦</span>
            AI-POWERED SOFTWARE ENGINEERING
          </div>

          <h2>
            Transform your idea into a
            <span> Working Application.</span>
          </h2>

          <p className="hero-description">
            Transform natural language requirements into runnable software
            prototypes using specialized AI agents, LangGraph orchestration
            and Retrieval-Augmented Generation. Generate application code,
            validate it through MCP and download verified project archives.
          </p>

          {/* =================================================
              PROJECT INPUT
          ================================================= */}

          <div className="input-card">

            <div className="input-header">

              <div>

                <span className="input-label">
                  PROJECT IDEA
                </span>

                <span className="input-hint">
                  Describe the software you want to build
                </span>

              </div>

              <span className="ai-badge">
                AI AGENTS
              </span>

            </div>

            <textarea
              value={projectIdea}
              onChange={(e) =>
                setProjectIdea(e.target.value)
              }
              placeholder="Example: Build a library management application with books, members, borrowing records, stock management and business validation rules..."
              rows="5"
            />

            <div className="input-footer">

              <span>
                {projectIdea.length} characters
              </span>

              <button
                className="generate-button"
                onClick={generateBlueprint}
                disabled={loading}
              >

                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Generating...
                  </>
                ) : (
                  <>
                    Generate Application
                    <span className="arrow">→</span>
                  </>
                )}

              </button>

            </div>

          </div>

          {/* =================================================
              ERROR
          ================================================= */}

          {error && (
            <div className="error-box">

              <span>⚠</span>

              <div>

                <strong>
                  Generation failed
                </strong>

                <p>{error}</p>

              </div>

            </div>
          )}

        </section>

        {/* ===================================================
            WORKFLOW
        =================================================== */}

        <section className="workflow-section">

          <div className="section-heading">

            <div>

              <span className="section-kicker">
                AI WORKFLOW
              </span>

              <h3>
                SDLC Agent Pipeline
              </h3>

            </div>

            <span className="rag-status">
              <span className="status-dot"></span>
              RAG Knowledge Base Configured
            </span>

          </div>

          <WorkflowPipeline
            loading={loading}
            result={result}
          />

        </section>

        {/* ===================================================
            RESULTS
        =================================================== */}

        {result && (

          <section className="results-section">

            <div className="section-heading">

              <div>

                <span className="section-kicker">
                  GENERATED OUTPUT
                </span>

                <h3>
                  Enterprise SDLC Application
                </h3>

              </div>

              <div className="success-badge">
                <span>✓</span>
                Generation Complete
              </div>

            </div>

            {/* =================================================
                RESULT TABS
            ================================================= */}

            <div className="result-tabs">

              {workflowSteps.map((step) => (

                <button
                  key={step.id}
                  className={
                    activeTab === step.id
                      ? "selected"
                      : ""
                  }
                  onClick={() =>
                    setActiveTab(step.id)
                  }
                >
                  {step.title}
                </button>

              ))}

            </div>

            {/* =================================================
                RESULT PANEL
            ================================================= */}

            <div className="result-panel">

              {activeTab === "requirements" && (
                <RequirementsView
                  data={activeData}
                />
              )}

              {activeTab === "planning" && (
                <PlanningView
                  data={activeData}
                />
              )}

              {activeTab === "architecture" && (
                <ArchitectureView
                  data={activeData}
                />
              )}

              {activeTab === "tech_stack" && (
                <TechStackView
                  data={activeData}
                />
              )}

              {activeTab === "database" && (
                <DatabaseView
                  data={activeData}
                />
              )}

              {activeTab === "roadmap" && (
                <RoadmapView
                  data={activeData}
                />
              )}

            </div>

          </section>

        )}

        {/* ===================================================
            TECHNOLOGIES
        =================================================== */}

        <section className="technology-section">

          <span>POWERED BY</span>

          <div className="technology-list">
            <div>LangGraph</div>
            <div>RAG</div>
            <div>ChromaDB</div>
            <div>FastAPI</div>
            <div>Groq LLM</div>
            <div>React</div>
          </div>

        </section>

      </main>

      {/* =====================================================
          FOOTER
      ===================================================== */}

      <footer>

        <span>
          AI Enterprise SDLC Automation Platform
        </span>

        <span>
          V4.2 • Academic Research Prototype • 2026
        </span>

      </footer>

    </div>
  );
}

/* =========================================================
   REQUIREMENTS VIEW
========================================================= */

function RequirementsView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      {/* Project */}

      <div className="project-title">

        <span>PROJECT</span>

        <h4>
          {displayValue(data.project_name)}
        </h4>

      </div>

      {/* Overview */}

      <div className="overview-box">

        <span className="data-label">
          OVERVIEW
        </span>

        <p>
          {displayValue(data.overview)}
        </p>

      </div>

      {/* Requirement Grid */}

      <div className="data-grid">

        <DataList
          title="Functional Requirements"
          items={data.functional_requirements}
        />

        <DataList
          title="Non-Functional Requirements"
          items={
            data.non_functional_requirements
          }
        />

        <DataList
          title="Modules"
          items={data.modules}
        />

        {/* Technology / Complexity */}

        <div className="info-card">

          <span className="data-label">
            COMPLEXITY
          </span>

          <strong>
            {displayValue(data.complexity)}
          </strong>

          <span className="data-label second-label">
            TECHNOLOGY STACK
          </span>

          <TechnologyStack
            stack={data.technology_stack}
          />

        </div>

      </div>

    </div>
  );
}

/* =========================================================
   TECHNOLOGY STACK
========================================================= */

function TechnologyStack({ stack }) {

  if (!stack) {
    return (
      <p>
        Not specified
      </p>
    );
  }

  /* Array */

  if (Array.isArray(stack)) {

    return (

      <div className="tech-tags">

        {stack.map((tech, index) => (

          <span
            className="tech-tag"
            key={index}
          >
            {displayValue(tech)}
          </span>

        ))}

      </div>

    );
  }

  /* Object */

  if (
    typeof stack === "object" &&
    stack !== null
  ) {

    return (

      <div className="tech-object">

        {Object.entries(stack).map(
          ([key, value]) => (

            <div
              className="tech-row"
              key={key}
            >

              <span className="tech-key">
                {formatKey(key)}
              </span>

              <span className="tech-value">
                {displayValue(value)}
              </span>

            </div>

          )
        )}

      </div>
    );
  }

  /* String / number */

  return (
    <p>
      {displayValue(stack)}
    </p>
  );
}

/* =========================================================
   PLANNING VIEW
========================================================= */

function PlanningView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      <div className="project-title">

        <span>
          DEVELOPMENT PLAN
        </span>

        <h4>
          {displayValue(data.project_name)}
        </h4>

      </div>

      <div className="planning-content">

        {Object.entries(data).map(
          ([key, value]) => {

            if (key === "project_name") {
              return null;
            }

            return (

              <div
                className="plan-card"
                key={key}
              >

                <span className="data-label">
                  {formatKey(key).toUpperCase()}
                </span>

                {Array.isArray(value) ? (

                  <ul>

                    {value.map(
                      (item, index) => (

                        <li key={index}>
                          {displayValue(item)}
                        </li>

                      )
                    )}

                  </ul>

                ) : (

                  <p>
                    {displayValue(value)}
                  </p>

                )}

              </div>

            );
          }
        )}

      </div>

    </div>
  );
}

/* =========================================================
   ARCHITECTURE VIEW
========================================================= */

function ArchitectureView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      {/* Header */}

      <div className="architecture-header">

        <div>

          <span className="data-label">
            ARCHITECTURE PATTERN
          </span>

          <h4>
            {displayValue(
              data.architecture_pattern
            )}
          </h4>

        </div>

        <span className="rag-applied">
          ✦ Enterprise RAG Applied
        </span>

      </div>

      {/* Overview */}

      <div className="overview-box">

        <span className="data-label">
          ARCHITECTURE OVERVIEW
        </span>

        <p>
          {displayValue(
            data.architecture_overview
          )}
        </p>

      </div>

      {/* Components */}

      <div className="subsection">

        <span className="data-label">
          SYSTEM COMPONENTS
        </span>

        <div className="component-grid">

          {Array.isArray(data.components) &&
            data.components.map(
              (component, index) => (

                <div
                  className="component-card"
                  key={index}
                >

                  <div className="component-icon">
                    ◆
                  </div>

                  <div>

                    <h5>
                      {displayValue(
                        component.name
                      )}
                    </h5>

                    <p>
                      {displayValue(
                        component.responsibility
                      )}
                    </p>

                    <span>
                      {displayValue(
                        component.technology
                      )}
                    </span>

                  </div>

                </div>

              )
            )}

        </div>

      </div>

      {/* Architecture Columns */}

      <div className="architecture-columns">

        {/* APIs */}

        <div className="subsection">

          <span className="data-label">
            API ENDPOINTS
          </span>

          <div className="endpoint-list">

            {Array.isArray(
              data.api_endpoints
            ) &&
              data.api_endpoints.map(
                (endpoint, index) => (

                  <div
                    className="endpoint"
                    key={index}
                  >

                    <span className="method">
                      {displayValue(
                        endpoint.method
                      )}
                    </span>

                    <code>
                      {displayValue(
                        endpoint.path
                      )}
                    </code>

                    <p>
                      {displayValue(
                        endpoint.purpose
                      )}
                    </p>

                  </div>

                )
              )}

          </div>

        </div>

        {/* Security */}

        <div className="subsection">

          <span className="data-label">
            SECURITY MEASURES
          </span>

          <ul className="security-list">

            {Array.isArray(
              data.security_measures
            ) &&
              data.security_measures.map(
                (item, index) => (

                  <li key={index}>

                    <span>✓</span>

                    {displayValue(item)}

                  </li>

                )
              )}

          </ul>

        </div>

      </div>

      {/* Deployment */}

      <div className="deployment-box">

        <span className="data-label">
          DEPLOYMENT STRATEGY
        </span>

        <p>
          {displayValue(
            data.deployment_strategy
          )}
        </p>

      </div>

    </div>
  );
}

/* =========================================================
   TECH STACK VIEW
========================================================= */

function TechStackView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      <div className="project-title">

        <span>
          TECHNOLOGY STACK
        </span>

        <h4>
          {displayValue(data.project_name)}
        </h4>

      </div>

      {data.architecture_alignment && (

        <div className="overview-box">

          <span className="data-label">
            ARCHITECTURE ALIGNMENT
          </span>

          <p>
            {displayValue(
              data.architecture_alignment
            )}
          </p>

        </div>

      )}

      <div className="tech-stack-grid">

        {Array.isArray(data.technology_stack) &&
          data.technology_stack.map(
            (item, index) => (

              <div
                className="tech-stack-card"
                key={index}
              >

                <div className="tech-stack-number">
                  {String(index + 1).padStart(2, "0")}
                </div>

                <div className="tech-stack-content">

                  <span className="tech-category">
                    {displayValue(
                      item.category
                    )}
                  </span>

                  <h4>
                    {displayValue(
                      item.technology
                    )}
                  </h4>

                  <p>
                    {displayValue(
                      item.purpose
                    )}
                  </p>

                </div>

              </div>

            )
          )}

      </div>

    </div>
  );
}

/* =========================================================
   DATABASE VIEW
========================================================= */

function DatabaseView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      {/* Database Header */}

      <div className="project-title">

        <span>
          DATABASE DESIGN
        </span>

        <h4>
          {displayValue(data.project_name)}
        </h4>

      </div>


      {/* Database Summary */}

      <div className="database-summary">

        <div className="info-card">

          <span className="data-label">
            DATABASE TYPE
          </span>

          <strong>
            {displayValue(
              data.database_type
            )}
          </strong>

        </div>


        <div className="info-card">

          <span className="data-label">
            SCHEMA
          </span>

          <strong>
            {displayValue(
              data.schema_name
            )}
          </strong>

        </div>


        <div className="info-card">

          <span className="data-label">
            ENTITIES
          </span>

          <strong>
            {data.entities?.length || 0}
          </strong>

        </div>


        <div className="info-card">

          <span className="data-label">
            RELATIONSHIPS
          </span>

          <strong>
            {data.relationships?.length || 0}
          </strong>

        </div>

      </div>


      {/* Database Entities */}

      <div className="subsection">

        <span className="data-label">
          DATABASE ENTITIES
        </span>

        <div className="database-entity-grid">

          {Array.isArray(data.entities) &&
            data.entities.map(
              (entity, index) => (

                <div
                  className="database-entity-card"
                  key={index}
                >

                  <div className="database-entity-header">

                    <div className="database-entity-number">
                      {String(index + 1).padStart(2, "0")}
                    </div>

                    <h4>
                      {displayValue(
                        entity.name
                      )}
                    </h4>

                  </div>

                  <p>
                    {displayValue(
                      entity.purpose
                    )}
                  </p>

                  <span className="data-label">
                    KEY FIELDS
                  </span>

                  <div className="field-tags">

                    {Array.isArray(
                      entity.key_fields
                    ) &&
                      entity.key_fields.map(
                        (field, fieldIndex) => (

                          <span
                            className="field-tag"
                            key={fieldIndex}
                          >
                            {displayValue(field)}
                          </span>

                        )
                      )}

                  </div>

                </div>

              )
            )}

        </div>

      </div>


      {/* Relationships */}

      <div className="subsection">

        <span className="data-label">
          RELATIONSHIPS
        </span>

        <div className="relationship-list">

          {Array.isArray(data.relationships) &&
            data.relationships.map(
              (relationship, index) => (

                <div
                  className="relationship-card"
                  key={index}
                >

                  <strong>
                    {displayValue(
                      relationship.from_entity
                    )}
                  </strong>

                  <span className="relationship-arrow">
                    →
                  </span>

                  <strong>
                    {displayValue(
                      relationship.to_entity
                    )}
                  </strong>

                  <span className="relationship-type">
                    {displayValue(
                      relationship.relationship
                    )}
                  </span>

                </div>

              )
            )}

        </div>

      </div>


      {/* Indexes and Constraints */}

      <div className="data-grid">

        <DataList
          title="DATABASE INDEXES"
          items={
            Array.isArray(data.indexes)
              ? data.indexes.map(
                  (index) =>
                    `${index.entity}: ${
                      index.fields?.join(", ")
                    }`
                )
              : []
          }
        />

        <DataList
          title="CONSTRAINTS"
          items={data.constraints}
        />

      </div>


      {/* Design Notes */}

      <div className="info-card">

        <span className="data-label">
          DESIGN NOTES
        </span>

        <ul>

          {Array.isArray(data.design_notes) &&
            data.design_notes.map(
              (note, index) => (

                <li key={index}>

                  <span className="bullet">
                    •
                  </span>

                  {displayValue(note)}

                </li>

              )
            )}

        </ul>

      </div>

    </div>
  );
}

/* =========================================================
   ROADMAP VIEW
========================================================= */

function RoadmapView({ data }) {

  if (!data) {
    return <EmptyState />;
  }

  return (

    <div className="data-view">

      <div className="roadmap-header">

        <div className="project-title">

          <span>
            IMPLEMENTATION ROADMAP
          </span>

          <h4>
            {displayValue(data.project_name)}
          </h4>

        </div>

        {data.total_duration && (

          <div className="roadmap-duration">

            <span>
              TOTAL DURATION
            </span>

            <strong>
              {displayValue(
                data.total_duration
              )}
            </strong>

          </div>

        )}

      </div>

      <div className="roadmap-list">

        {Array.isArray(data.milestones) &&
          data.milestones.map(
            (milestone, index) => (

              <div
                className="roadmap-card"
                key={index}
              >

                <div className="roadmap-number">
                  {String(index + 1).padStart(2, "0")}
                </div>

                <div className="roadmap-content">

                  <div className="roadmap-title-row">

                    <div>

                      <span className="data-label">
                        MILESTONE {index + 1}
                      </span>

                      <h4>
                        {displayValue(
                          milestone.name
                        )}
                      </h4>

                    </div>

                    <span className="roadmap-duration-small">
                      {displayValue(
                        milestone.duration
                      )}
                    </span>

                  </div>

                  <p className="roadmap-objective">
                    {displayValue(
                      milestone.objective
                    )}
                  </p>

                  {/* Deliverables */}

                  {Array.isArray(
                    milestone.deliverables
                  ) &&
                    milestone.deliverables.length > 0 && (

                      <div className="roadmap-section">

                        <span className="data-label">
                          DELIVERABLES
                        </span>

                        <ul>

                          {milestone.deliverables.map(
                            (item, itemIndex) => (

                              <li key={itemIndex}>

                                <span className="bullet">
                                  •
                                </span>

                                {displayValue(item)}

                              </li>

                            )
                          )}

                        </ul>

                      </div>

                    )}

                  {/* Dependencies */}

                  {Array.isArray(
                    milestone.dependencies
                  ) &&
                    milestone.dependencies.length > 0 && (

                      <div className="roadmap-section">

                        <span className="data-label">
                          DEPENDENCIES
                        </span>

                        <div className="dependency-tags">

                          {milestone.dependencies.map(
                            (
                              dependency,
                              dependencyIndex
                            ) => (

                              <span
                                className="dependency-tag"
                                key={dependencyIndex}
                              >
                                {displayValue(
                                  dependency
                                )}
                              </span>

                            )
                          )}

                        </div>

                      </div>

                    )}

                </div>

              </div>

            )
          )}

      </div>

    </div>
  );
}

/* =========================================================
   DATA LIST
========================================================= */

function DataList({ title, items }) {

  return (

    <div className="info-card">

      <span className="data-label">
        {title}
      </span>

      <ul>

        {Array.isArray(items) &&
          items.map((item, index) => (

            <li key={index}>

              <span className="bullet">
                •
              </span>

              {displayValue(item)}

            </li>

          ))}

      </ul>

    </div>
  );
}

/* =========================================================
   EMPTY STATE
========================================================= */

function EmptyState() {

  return (

    <div className="empty-state">

      <div>✦</div>

      <h4>
        No data available
      </h4>

      <p>
        Generate an application to
        view this section.
      </p>

    </div>
  );
}

export default App;