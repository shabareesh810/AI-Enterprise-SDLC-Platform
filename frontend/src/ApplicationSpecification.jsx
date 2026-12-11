
export default function ApplicationSpecification({
  specification
}) {
  if (!specification) return null;

  const operations = specification.operations || [];
  const limitations = specification.limitations || [];

  const styles = {
    section: {
      background: "#ffffff",
      border: "1px solid #e2e8f0",
      borderRadius: "16px",
      padding: "24px",
      margin: "24px auto",
      maxWidth: "1200px",
      color: "#0f172a"
    },
    grid: {
      display: "grid",
      gridTemplateColumns:
        "repeat(auto-fit, minmax(280px, 1fr))",
      gap: "16px",
      marginTop: "20px"
    },
    card: {
      background: "#f8fafc",
      border: "1px solid #e2e8f0",
      borderRadius: "12px",
      padding: "18px"
    },
    tag: {
      display: "inline-block",
      background: "#dbeafe",
      color: "#1d4ed8",
      borderRadius: "6px",
      padding: "5px 10px",
      fontSize: "12px",
      fontWeight: 600
    }
  };

  return (
    <section style={styles.section}>

      <span style={styles.tag}>
        APPLICATION SPECIFICATION AGENT
      </span>

      <h2 style={{ marginTop: "16px" }}>
        AI-Generated Business Operations
      </h2>

      <p style={{ color: "#64748b" }}>
        {specification.overview}
      </p>

      <div style={{
        display: "flex",
        gap: "16px",
        flexWrap: "wrap",
        marginTop: "20px"
      }}>

        <div style={styles.card}>
          <strong style={{ fontSize: "28px" }}>
            {operations.length}
          </strong>
          <div>Business Operations</div>
        </div>

        <div style={styles.card}>
          <strong style={{ fontSize: "28px" }}>
            {operations.reduce(
              (total, operation) =>
                total + (operation.rules || []).length,
              0
            )}
          </strong>
          <div>Business Rules</div>
        </div>

        <div style={styles.card}>
          <strong style={{ fontSize: "28px" }}>
            {new Set(
              operations.map(operation => operation.entity)
            ).size}
          </strong>
          <div>Entities with Operations</div>
        </div>

      </div>

      <div style={styles.grid}>

        {operations.map(operation => (

          <article
            key={operation.name}
            style={styles.card}
          >

            <span style={styles.tag}>
              {operation.operation_type.replaceAll("_", " ")}
            </span>

            <h3 style={{ marginTop: "14px" }}>
              {operation.label}
            </h3>

            <p style={{
              color: "#64748b",
              fontSize: "14px"
            }}>
              {operation.description}
            </p>

            <p>
              <strong>Entity: </strong>
              {operation.entity}
            </p>

            {!!operation.inputs?.length && (
              <>
                <h4>Operation Inputs</h4>

                {operation.inputs.map(input => (
                  <div
                    key={input.name}
                    style={{
                      fontSize: "13px",
                      padding: "5px 0"
                    }}
                  >
                    {input.name}
                    {" — "}
                    {input.data_type}
                    {input.required ? " (Required)" : ""}
                  </div>
                ))}
              </>
            )}

            {!!operation.filter_fields?.length && (
              <p>
                <strong>Filters: </strong>
                {operation.filter_fields.join(", ")}
              </p>
            )}

            {!!operation.rules?.length && (
              <>
                <h4>Validation Rules</h4>

                {operation.rules.map((rule, index) => (
                  <p
                    key={index}
                    style={{
                      fontSize: "13px",
                      color: "#475569"
                    }}
                  >
                    • {rule.message}
                  </p>
                ))}
              </>
            )}

          </article>

        ))}

      </div>

      <div style={{
        marginTop: "24px",
        padding: "16px",
        borderRadius: "10px",
        background: "#fff7ed",
        border: "1px solid #fed7aa"
      }}>

        <h3>Generation Limitations</h3>

        <p>
          Generated applications are functional prototypes
          using supported database operations and business rules.
          Production deployment requires additional security,
          testing and human review.
        </p>

        <p>
          External integrations, authentication, AI predictions
          and notification delivery are not automatically
          implemented unless explicitly supported.
        </p>

        {limitations.map((limitation, index) => (
          <p key={index}>• {limitation}</p>
        ))}

      </div>

    </section>
  );
}
