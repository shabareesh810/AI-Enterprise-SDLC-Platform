def generate_result_frontend():

    return '''
import React, { useState, useEffect } from "react";

const API =
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000/api";

function formatLabel(value) {

    return String(value)
        .replaceAll("_", " ")
        .replace(/\\b\\w/g, c => c.toUpperCase());
}

function recordLabel(record) {

    const preferred = [
        "name", "full_name", "title",
        "product_name", "category_name",
        "supplier_name", "student_name",
        "patient_name", "doctor_name",
        "employee_name", "email", "code"
    ];

    for (const field of preferred) {

        if (
            typeof record[field] === "string" &&
            record[field].trim()
        ) {
            return record[field];
        }
    }

    const fallback = Object.entries(record).find(
        ([key, value]) =>
            key !== "id" &&
            typeof value === "string" &&
            value.trim()
    );

    return fallback
        ? fallback[1]
        : `Record #${record.id}`;
}

function DisplayValue({
    field,
    value,
    relationships,
    references
}) {

    if (value === null || value === undefined) {
        return <span className="result-muted">Not set</span>;
    }

    const target = relationships[field];

    if (target) {

        const related = references[target]?.find(
            record => String(record.id) === String(value)
        );

        return (
            <span>
                {related
                    ? `${recordLabel(related)} (#${value})`
                    : `Record #${value}`}
            </span>
        );
    }

    if (typeof value === "boolean") {

        return (
            <span className={
                value
                    ? "result-boolean result-true"
                    : "result-boolean result-false"
            }>
                {value ? "Yes" : "No"}
            </span>
        );
    }

    if (typeof value === "number") {

        return (
            <span>
                {field === "id"
                    ? value
                    : value.toLocaleString(
                        undefined,
                        { maximumFractionDigits: 10 }
                    )}
            </span>
        );
    }

    if (typeof value === "object") {
        return <span>{JSON.stringify(value)}</span>;
    }

    return <span>{String(value)}</span>;
}

export default function OperationResult({
    response,
    operation,
    entities
}) {

    const [references, setReferences] = useState({});

    const entity = operation?.entity;

    const relationships =
        entities?.[entity]?.relationships || {};

    useEffect(() => {

        const controller = new AbortController();

        const targets = [
            ...new Set(Object.values(relationships))
        ];

        setReferences({});

        Promise.all(
            targets.map(async target => {

                try {

                    const response = await fetch(
                        `${API}/records/${encodeURIComponent(target)}`,
                        { signal: controller.signal }
                    );

                    if (!response.ok) {
                        return [target, []];
                    }

                    const records = await response.json();

                    return [
                        target,
                        Array.isArray(records)
                            ? records : []
                    ];

                } catch {
                    return [target, []];
                }
            })
        ).then(entries => {

            if (!controller.signal.aborted) {
                setReferences(
                    Object.fromEntries(entries)
                );
            }
        });

        return () => controller.abort();

    }, [response, entity, entities]);

    if (!response) return null;

    const data = response.result;

    const isAggregate =
        operation?.operation_type === "aggregate";

    const records = Array.isArray(data)
        ? data
        : Array.isArray(data?.records)
            ? data.records
            : null;

    const columns = records
        ? [...new Set(
            records.flatMap(
                record => Object.keys(record)
            )
        )]
        : [];

    const fieldLabel = field =>
        relationships[field]
            ? formatLabel(relationships[field])
            : formatLabel(field);

    return (

        <div className="professional-result">

            <div className="result-heading">

                <span className="result-check">✓</span>

                <div>

                    <h3>
                        {response.message ||
                            "Operation completed successfully"}
                    </h3>

                    <p>
                        {operation?.label ||
                            formatLabel(response.operation || "Result")}
                    </p>

                </div>

            </div>

            {isAggregate ? (

                <div className="result-metric">

                    <span>
                        {formatLabel(
                            data?.aggregation ||
                            operation?.aggregation ||
                            "Result"
                        )}
                        {operation?.target_field
                            ? ` — ${formatLabel(operation.target_field)}`
                            : ""}
                    </span>

                    <strong>
                        <DisplayValue
                            field="value"
                            value={
                                data &&
                                typeof data === "object"
                                    ? data.value
                                    : data
                            }
                            relationships={{}}
                            references={{}}
                        />
                    </strong>

                </div>

            ) : records !== null ? (

                <div className="result-records">

                    <p className="result-count">
                        {data?.count ?? records.length}
                        {" "}records found
                    </p>

                    {records.length === 0 ? (

                        <div className="result-empty">
                            No matching records found.
                        </div>

                    ) : (

                        <div className="result-table-wrapper">

                            <table className="result-table">

                                <thead>
                                    <tr>
                                        {columns.map(field => (
                                            <th key={field}>
                                                {fieldLabel(field)}
                                            </th>
                                        ))}
                                    </tr>
                                </thead>

                                <tbody>
                                    {records.map((record, index) => (
                                        <tr key={record.id ?? index}>
                                            {columns.map(field => (
                                                <td key={field}>
                                                    <DisplayValue
                                                        field={field}
                                                        value={record[field]}
                                                        relationships={relationships}
                                                        references={references}
                                                    />
                                                </td>
                                            ))}
                                        </tr>
                                    ))}
                                </tbody>

                            </table>

                        </div>

                    )}

                </div>

            ) : data && typeof data === "object" ? (

                <div className="result-details">

                    <h4>
                        {recordLabel(data)}
                    </h4>

                    <div className="result-grid">

                        {Object.entries(data).map(
                            ([field, value]) => (

                                <div
                                    className="result-field"
                                    key={field}
                                >

                                    <span className="result-label">
                                        {fieldLabel(field)}
                                    </span>

                                    <strong>
                                        <DisplayValue
                                            field={field}
                                            value={value}
                                            relationships={relationships}
                                            references={references}
                                        />
                                    </strong>

                                </div>
                            )
                        )}

                    </div>

                </div>

            ) : (

                <div className="result-empty">

                    <DisplayValue
                        field="result"
                        value={data}
                        relationships={{}}
                        references={{}}
                    />

                </div>

            )}

            <details className="result-raw">

                <summary>View raw response</summary>

                <pre>
                    {JSON.stringify(data, null, 2)}
                </pre>

            </details>

        </div>
    );
}
'''


def generate_result_css():

    return """
.professional-result {
    margin-top: 20px;
    padding: 22px;
    border: 1px solid #bbdfc9;
    background: #f7fdf9;
    border-radius: 12px;
    color: #172033;
}

.result-heading {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
}

.result-check {
    display: grid;
    place-items: center;
    width: 36px;
    height: 36px;
    flex-shrink: 0;
    border-radius: 50%;
    background: #dcfce7;
    color: #15803d;
    font-size: 20px;
    font-weight: 700;
}

.result-heading h3 {
    margin: 0;
    color: #166534;
    font-size: 17px;
}

.result-heading p {
    margin: 5px 0 0;
    font-size: 13px;
    color: #64748b;
}

.result-details h4 {
    font-size: 20px;
    margin: 0 0 16px;
    color: #0f172a;
}

.result-grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(160px, 1fr));
    gap: 12px;
}

.result-field {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 14px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    overflow-wrap: anywhere;
}

.result-label {
    font-size: 12px;
    color: #64748b;
}

.result-field strong {
    font-size: 16px;
    color: #0f172a;
}

.result-boolean {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}

.result-true {
    color: #166534;
    background: #dcfce7;
}

.result-false {
    color: #475569;
    background: #e2e8f0;
}

.result-metric {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 24px;
    background: #ffffff;
    border: 1px solid #dce7df;
    border-radius: 10px;
}

.result-metric > span {
    font-size: 14px;
    color: #64748b;
}

.result-metric > strong {
    font-size: 36px;
    color: #0f172a;
}

.result-count {
    font-size: 13px;
    color: #475569;
}

.result-table-wrapper {
    overflow-x: auto;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}

.result-table {
    width: 100%;
    border-collapse: collapse;
    background: #ffffff;
    font-size: 13px;
}

.result-table th,
.result-table td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
    white-space: nowrap;
}

.result-table th {
    background: #f1f5f9;
    color: #475569;
    font-weight: 600;
}

.result-empty {
    padding: 20px;
    background: #ffffff;
    color: #64748b;
    border-radius: 8px;
    text-align: center;
}

.result-muted {
    color: #94a3b8;
    font-weight: 400;
}

.result-raw {
    margin-top: 18px;
    font-size: 12px;
    color: #64748b;
}

.result-raw summary {
    cursor: pointer;
}

.result-raw pre {
    overflow-x: auto;
    padding: 12px;
    background: #f1f5f9;
    border-radius: 8px;
    color: #334155;
}

@media (max-width: 600px) {
    .professional-result {
        padding: 14px;
    }

    .result-grid {
        grid-template-columns: 1fr;
    }
}
"""
