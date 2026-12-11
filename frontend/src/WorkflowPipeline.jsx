import "./WorkflowPipeline.css";

const stages = [
    {
        title: "Requirement Analysis",
        icon: "📋",
        type: "AI AGENT",
        description: "Analyze project requirements"
    },
    {
        title: "Requirement Coverage",
        icon: "🎯",
        type: "AI AGENT",
        description: "Identify required features"
    },
    {
        title: "Project Planning",
        icon: "📝",
        type: "AI AGENT",
        description: "Plan project development"
    },
    {
        title: "System Architecture",
        icon: "🏗️",
        type: "AI AGENT",
        description: "Design system components"
    },
    {
        title: "Technology Stack",
        icon: "⚙️",
        type: "AI + RAG",
        description: "Retrieve and recommend technologies"
    },
    {
        title: "Database Design",
        icon: "🗄️",
        type: "AI AGENT",
        description: "Define entities and relationships"
    },
    {
        title: "Development Roadmap",
        icon: "🗺️",
        type: "AI AGENT",
        description: "Organize implementation phases"
    },
    {
        title: "Application Specification",
        icon: "📐",
        type: "AI AGENT",
        description: "Define functional operations"
    },
    {
        title: "Project Builder",
        icon: "💻",
        type: "CODE GENERATOR",
        description: "Generate application source files"
    },
    {
        title: "MCP Validation",
        icon: "🛡️",
        type: "MCP TOOLS",
        description: "Execute seven static and runtime validation tools"
    },
    {
        title: "Archive Approval",
        icon: "🔐",
        type: "SECURITY CHECK",
        description: "Verify ZIP fingerprint"
    },
    {
        title: "Project Delivery",
        icon: "📦",
        type: "OUTPUT",
        description: "Prepare approved ZIP for download"
    }
];

export default function WorkflowPipeline({
    loading,
    result
}) {

    const approved =
        result?.mcp_validation?.passed === true &&
        result?.mcp_validation?.tools_passed === 7 &&
        Boolean(result?.download_url);

    const completed =
        Boolean(result?.generated_project) && approved;

    const status = completed
        ? "completed"
        : loading
            ? "processing"
            : "waiting";

    return (

        <div className="pipeline-container">

            <div className="pipeline-summary">

                <div className="pipeline-stat">
                    <strong>8</strong>
                    <span>AI Agents</span>
                </div>

                <div className="pipeline-stat">
                    <strong>12</strong>
                    <span>Pipeline Stages</span>
                </div>

                <div className="pipeline-stat">
                    <strong>7</strong>
                    <span>MCP Tools</span>
                </div>

                <div className="pipeline-stat">
                    <strong>{completed ? "Ready" : "Pending"}</strong>
                    <span>Project Delivery</span>
                </div>

            </div>

            <div
                className={`pipeline-status ${status}`}
                role="status"
            >

                {completed
                    ? "Generation and validation completed"
                    : loading
                        ? "Workflow request in progress"
                        : "Ready to generate your application"}

            </div>

            <div className="pipeline-grid">

                {stages.map((stage, index) => (

                    <article
                        key={stage.title}
                        className={`pipeline-stage ${
                            completed ? "verified" : ""
                        }`}
                    >

                        <div className="pipeline-stage-top">

                            <span className="pipeline-index">
                                {String(index + 1).padStart(2, "0")}
                            </span>

                            <span className="pipeline-stage-status">
                                {completed ? "✓" : "○"}
                            </span>

                        </div>

                        <div className="pipeline-icon">
                            {stage.icon}
                        </div>

                        <span className="pipeline-type">
                            {stage.type}
                        </span>

                        <h4>{stage.title}</h4>

                        <p>{stage.description}</p>

                    </article>

                ))}

            </div>

            <p className="pipeline-note">

                {loading
                    ? "The backend is processing your request. Individual stage progress is not currently streamed."
                    : completed
                        ? "The backend returned a completed generation with MCP validation and an approved download."
                        : "Stages are shown in execution order. Completion is confirmed after the backend returns its result."}

            </p>

        </div>
    );
}
