def generate_relationship_frontend():

    return '''
import React, { useState, useEffect } from "react";

const API =
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000/api";

function recordLabel(record) {

    const preferred = [
        "name",
        "full_name",
        "title",
        "product_name",
        "category_name",
        "supplier_name",
        "student_name",
        "patient_name",
        "doctor_name",
        "employee_name",
        "email",
        "code"
    ];

    for (const field of preferred) {

        if (
            typeof record[field] === "string" &&
            record[field].trim()
        ) {
            return `${record[field]} (#${record.id})`;
        }
    }

    const fallback = Object.entries(record).find(
        ([key, value]) =>
            key !== "id" &&
            typeof value === "string" &&
            value.trim()
    );

    return fallback
        ? `${fallback[1]} (#${record.id})`
        : `Record #${record.id}`;
}

export default function RelationshipSelect({
    target,
    label,
    value,
    required = false,
    onChange,
    refreshKey = 0
}) {

    const [records, setRecords] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [reload, setReload] = useState(0);

    useEffect(() => {

        const controller = new AbortController();

        setLoading(true);
        setError("");
        setRecords([]);

        fetch(
            `${API}/records/${encodeURIComponent(target)}`,
            { signal: controller.signal }
        )
        .then(async response => {

            if (!response.ok) {
                throw new Error(
                    "Unable to load related records"
                );
            }

            const data = await response.json();

            if (!Array.isArray(data)) {
                throw new Error("Invalid records response");
            }

            return data;
        })
        .then(data => {

            if (!controller.signal.aborted) {
                setRecords(data);
            }
        })
        .catch(e => {

            if (!controller.signal.aborted) {
                setError(e.message);
            }
        })
        .finally(() => {

            if (!controller.signal.aborted) {
                setLoading(false);
            }
        });

        return () => controller.abort();

    }, [target, refreshKey, reload]);

    const selected = value == null ? "" : String(value);

    const exists = records.some(
        record => String(record.id) === selected
    );

    const entityLabel = label ||
        target.replaceAll("_", " ");

    return (

        <div className="relationship-control">

            <select
                aria-label={entityLabel}
                value={selected}
                required={required}
                onChange={e => onChange(e.target.value)}
            >

                <option value="">
                    {loading
                        ? "Loading records..."
                        : error
                            ? "Unable to load records"
                            : `Select ${entityLabel}`}
                </option>

                {selected !== "" && !exists && (
                    <option value={selected} disabled>
                        {loading
                            ? `Loading record #${selected}`
                            : `Unavailable record #${selected}`}
                    </option>
                )}

                {!loading && !error && records.map(
                    record => (
                        <option
                            key={record.id}
                            value={String(record.id)}
                        >
                            {recordLabel(record)}
                        </option>
                    )
                )}

            </select>

            <button
                type="button"
                className="relationship-refresh"
                disabled={loading}
                onClick={() => setReload(n => n + 1)}
            >
                {loading ? "Loading..." : "Refresh options"}
            </button>

            {error && (
                <small className="error">{error}</small>
            )}

            {!loading && !error && !records.length && (
                <small className="relationship-hint">
                    No records available. Create a record
                    in {entityLabel} first.
                </small>
            )}

        </div>
    );
}
'''


def generate_relationship_css():

    return """
.relationship-control {
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
}

.relationship-control select {
    width: 100%;
    min-width: 0;
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: white;
    color: #172033;
    font: inherit;
    box-sizing: border-box;
}

.relationship-control select:focus {
    outline: 2px solid #93c5fd;
    border-color: #2563eb;
}

.relationship-control .relationship-refresh {
    align-self: flex-start;
    background: transparent;
    color: #2563eb;
    font-size: 11px;
    padding: 4px 0;
    margin: 0;
}

.relationship-hint {
    color: #64748b;
    font-size: 12px;
    line-height: 1.5;
    text-transform: none;
}
"""
